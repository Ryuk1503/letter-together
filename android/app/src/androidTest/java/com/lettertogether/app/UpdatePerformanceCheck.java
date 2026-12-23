package com.lettertogether.app;

import android.content.Context;
import android.content.ContextWrapper;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.os.SystemClock;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.*;
import java.util.zip.*;
import org.json.*;

/** Isolated download checks. Never starts the app, registers an identity or sends mail. */
final class UpdatePerformanceCheck {
    private static byte[] read(URL url)throws Exception{
        HttpURLConnection connection=(HttpURLConnection)url.openConnection();connection.setConnectTimeout(15000);connection.setReadTimeout(30000);
        try(InputStream in=connection.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
            byte[] buffer=new byte[65536];int n;while((n=in.read(buffer))!=-1)out.write(buffer,0,n);return out.toByteArray();
        }finally{connection.disconnect();}
    }
    private static String hash(File file)throws Exception{
        MessageDigest digest=MessageDigest.getInstance("SHA-256");try(InputStream input=new FileInputStream(file)){byte[] b=new byte[65536];int n;while((n=input.read(b))!=-1)digest.update(b,0,n);}
        StringBuilder out=new StringBuilder();for(byte value:digest.digest())out.append(String.format("%02x",value&255));return out.toString();
    }
    private static void require(boolean value,String text){if(!value)throw new AssertionError(text);}
    private static void unpack(byte[] bytes,File root)throws Exception{
        try(ZipInputStream zip=new ZipInputStream(new ByteArrayInputStream(bytes))){ZipEntry entry;byte[] b=new byte[65536];while((entry=zip.getNextEntry())!=null){
            File target=new File(root,entry.getName()).getCanonicalFile();require(target.toPath().startsWith(root.getCanonicalFile().toPath()),"Unsafe fixture path");target.getParentFile().mkdirs();
            try(OutputStream out=new FileOutputStream(target)){int n;while((n=zip.read(b))!=-1)out.write(b,0,n);}
        }}
    }
    private static void remove(File path){File[] children=path.listFiles();if(children!=null)for(File child:children)remove(child);path.delete();}
    private static final class Area extends ContextWrapper {
        final File files;final String key;
        Area(Context context,File files,String key){super(context);this.files=files;this.key=key;files.mkdirs();}
        @Override public File getFilesDir(){return files;}
        @Override public SharedPreferences getSharedPreferences(String name,int mode){return super.getSharedPreferences("ota-perf-"+key+"-"+name,mode);}
    }
    static String run(Context context,Bundle args)throws Exception{
        JSONObject fixtures=new JSONObject(new String(read(new URL(args.getString("fixtureUrl"))),StandardCharsets.UTF_8));
        File root=new File(context.getCacheDir(),"ota-perf-"+System.currentTimeMillis());root.mkdirs();String key=Long.toString(System.currentTimeMillis());
        byte[] base30=read(new URL(fixtures.getString("base30")));
        JSONObject output=new JSONObject();
        try{
            for(String kind:new String[]{"full","bundled","active","corrupt","bad_hash","bad_zip"}){
                Area area=new Area(context,new File(root,kind),key+kind);
                boolean active=kind.equals("active")||kind.equals("corrupt");
                if(active){
                    File old=new File(area.getFilesDir(),"web-bundles/30");old.mkdirs();unpack(base30,old);
                    new File(old,"obsolete.txt").createNewFile();
                    if(kind.equals("corrupt"))try(FileOutputStream file=new FileOutputStream(new File(old,"fonts/mali.ttf"))){file.write(7);}
                    area.getSharedPreferences("signed-web-updates",0).edit().putInt("current",30).commit();
                }
                UpdateManager manager=new UpdateManager(area);
                try{
                    byte[] signed=read(new URL(fixtures.getString(kind)));
                    UpdateManager.Offer offer=manager.verifyOffer(signed);require(offer!=null,"Missing offer");
                    int expectedBase=active?30:29;require(manager.version()==expectedBase,"Wrong isolated baseline");
                    CountDownLatch latch=new CountDownLatch(1);File[] result={null};Exception[] error={null};long[] loaded={0},network={0},lastVerify={0};int[] fallbacks={0};
                    long start=SystemClock.elapsedRealtime();
                    manager.download(offer,new UpdateManager.DownloadCallback(){
                        @Override public void progress(String phase,long count,long total){
                            if(phase.equals("verifying")){network[0]+=count;lastVerify[0]=SystemClock.elapsedRealtime();}
                            if(phase.equals("downloading"))loaded[0]=Math.max(loaded[0],total);
                            if(phase.equals("fallback"))fallbacks[0]++;
                        }
                        @Override public void complete(File directory,Exception failure){result[0]=directory;error[0]=failure;latch.countDown();}
                    });
                    require(latch.await(120,TimeUnit.SECONDS),"Update timed out");long end=SystemClock.elapsedRealtime();
                    if(kind.startsWith("bad_")){
                        require(error[0]!=null&&result[0]==null,"Invalid update accepted");require(!new File(area.getFilesDir(),"web-bundles/31").exists(),"Invalid version installed");
                    }else{
                        require(error[0]==null&&result[0]!=null,"Download failed: "+error[0]);
                        for(Iterator<String> names=offer.files.keys();names.hasNext();){String name=names.next();require(hash(new File(result[0],name)).equals(offer.files.getString(name)),"Wrong merged file "+name);}
                        require(!new File(result[0],"obsolete.txt").exists(),"Obsolete file copied");
                        require(!new File(area.getFilesDir(),"web-bundles/download.zip").exists(),"Archive left behind");
                        require(!new File(area.getFilesDir(),"web-bundles/pending-31").exists(),"Stage left behind");
                    }
                    require(manager.version()==expectedBase,"Update activated without consent");
                    require(kind.equals("corrupt")?fallbacks[0]==1:fallbacks[0]==0,"Wrong fallback count");
                    output.put(kind,new JSONObject().put("total_ms",end-start).put("downloaded_bytes",network[0]).put("copy_verify_ms",lastVerify[0]>0?end-lastVerify[0]:0).put("fallbacks",fallbacks[0]).put("rejected",error[0]!=null));
                    // Signature tampering must be rejected before any download.
                    JSONObject bad=new JSONObject(new String(signed,StandardCharsets.UTF_8));String encoded=bad.getString("signature");bad.put("signature",(encoded.charAt(0)=='A'?"B":"A")+encoded.substring(1));
                    boolean rejected=false;try{manager.verifyOffer(bad.toString().getBytes(StandardCharsets.UTF_8));}catch(Exception expected){rejected=true;}require(rejected,"Bad signature accepted");
                }finally{manager.close();area.getSharedPreferences("signed-web-updates",0).edit().clear().commit();}
            }
            return output.toString(2);
        }finally{remove(root);}
    }
}
