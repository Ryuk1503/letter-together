package com.lettertogether.app;

import android.content.Context;
import android.content.SharedPreferences;
import android.util.Base64;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.KeyFactory;
import java.security.MessageDigest;
import java.security.Signature;
import java.security.spec.X509EncodedKeySpec;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import org.json.JSONObject;

/** Signed web bundles only. Native code still requires an Android package update. */
final class UpdateManager {
    interface Callback { void complete(File directory,Exception error); }
    private final Context context;
    private final SharedPreferences prefs;
    private final File root;
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private final int bundledVersion;
    private boolean checking;
    private volatile boolean pageReady;

    UpdateManager(Context context) {
        this.context=context;this.prefs=context.getSharedPreferences("signed-web-updates",Context.MODE_PRIVATE);
        root=new File(context.getFilesDir(),"web-bundles");root.mkdirs();
        int baseline=1;
        try(InputStream stream=context.getAssets().open("web-version.json")) {baseline=new JSONObject(new String(read(stream,4096),StandardCharsets.UTF_8)).getInt("version");}catch(Exception ignored){}
        bundledVersion=baseline;
    }
    int version(){return Math.max(bundledVersion,prefs.getInt("current",bundledVersion));}
    File activeDirectory(){int version=version();File directory=new File(root,Integer.toString(version));return version>bundledVersion&&new File(directory,"index.html").isFile()?directory:null;}
    void recoverUnconfirmed(){if(prefs.getBoolean("trial",false))rollback();}
    void ready(){pageReady=true;if(prefs.getBoolean("trial",false))prefs.edit().putBoolean("trial",false).commit();}
    boolean rollbackIfUnready(){if(!pageReady&&prefs.getBoolean("trial",false)){rollback();return true;}return false;}
    private void rollback(){int bad=prefs.getInt("current",bundledVersion),previous=prefs.getInt("previous",bundledVersion);prefs.edit().putInt("current",Math.max(previous,bundledVersion)).putBoolean("trial",false).putInt("rejected",bad).commit();pageReady=false;}
    synchronized void activate(File directory)throws Exception{
        int next=Integer.parseInt(directory.getName());if(!directory.getCanonicalFile().getParentFile().equals(root.getCanonicalFile())||next<=version())throw new Exception("Invalid activation");
        if(!prefs.edit().putInt("previous",version()).putInt("current",next).putBoolean("trial",true).commit())throw new Exception("Cannot store update state");pageReady=false;
    }
    synchronized void check(Callback callback){
        if(checking){callback.complete(null,new IllegalStateException("Update check in progress"));return;}checking=true;
        worker.execute(()->{File result=null;Exception error=null;try{result=download();}catch(Exception failure){error=failure;}synchronized(this){checking=false;}callback.complete(result,error);});
    }
    private File download()throws Exception{
        HttpURLConnection connection=connection(new URL("https://"+BuildConfig.API_HOST+"/updates/manifest.json"));
        if(connection.getResponseCode()==404){connection.disconnect();return null;}
        byte[] envelope;try(InputStream stream=connection.getInputStream()){envelope=read(stream,65536);}finally{connection.disconnect();}
        JSONObject signed=new JSONObject(new String(envelope,StandardCharsets.UTF_8));byte[] payload=Base64.decode(signed.getString("payload"),Base64.DEFAULT);
        byte[] signature=Base64.decode(signed.getString("signature"),Base64.DEFAULT),keyBytes;
        try(InputStream stream=context.getAssets().open("update-public-key.txt")){keyBytes=Base64.decode(new String(read(stream,4096),StandardCharsets.UTF_8).trim(),Base64.DEFAULT);}
        Signature verifier=Signature.getInstance("SHA256withECDSA");verifier.initVerify(KeyFactory.getInstance("EC").generatePublic(new X509EncodedKeySpec(keyBytes)));verifier.update(payload);
        if(!verifier.verify(signature))throw new Exception("Untrusted update signature");
        JSONObject manifest=new JSONObject(new String(payload,StandardCharsets.UTF_8));int next=manifest.getInt("version");
        if(next<=version()||next==prefs.getInt("rejected",-1))return null;
        if(manifest.getInt("minNative")>BuildConfig.VERSION_CODE)throw new Exception("Native update required");
        long expected=manifest.getLong("size");if(expected<=0||expected>30*1024*1024)throw new Exception("Update too large");
        URL url=new URL(manifest.getString("url"));File archive=new File(root,"download.zip");MessageDigest digest=MessageDigest.getInstance("SHA-256");
        connection=connection(url);long count=0;
        try(InputStream in=connection.getInputStream();FileOutputStream out=new FileOutputStream(archive)){
            byte[] buffer=new byte[16384];int n;while((n=in.read(buffer))!=-1){count+=n;if(count>expected)throw new Exception("Update size mismatch");digest.update(buffer,0,n);out.write(buffer,0,n);}
        }finally{connection.disconnect();}
        StringBuilder hex=new StringBuilder();for(byte b:digest.digest())hex.append(String.format("%02x",b&255));
        if(count!=expected||!hex.toString().equals(manifest.getString("sha256")))throw new Exception("Update checksum mismatch");
        File stage=new File(root,"pending-"+next);if(stage.exists())remove(stage);if(!stage.mkdir())throw new Exception("Cannot stage update");
        long expanded=0;int entries=0;
        try(ZipInputStream zip=new ZipInputStream(new FileInputStream(archive))){ZipEntry entry;byte[] buffer=new byte[16384];
            while((entry=zip.getNextEntry())!=null){String name=entry.getName();
                if(++entries>256||name.startsWith("/")||name.contains("\\")||name.contains(".."))throw new Exception("Invalid update path");
                File target=new File(stage,name).getCanonicalFile();if(!target.toPath().startsWith(stage.getCanonicalFile().toPath()))throw new Exception("Unsafe update path");
                if(entry.isDirectory()){target.mkdirs();continue;}
                if(!name.equals("index.html")&&!name.equals("online.js")&&!name.equals("runtime-config.js")&&!name.startsWith("fonts/")&&!name.startsWith("assets/"))throw new Exception("Unexpected update file");
                target.getParentFile().mkdirs();try(FileOutputStream output=new FileOutputStream(target)){int n;while((n=zip.read(buffer))!=-1){expanded+=n;if(expanded>80*1024*1024)throw new Exception("Expanded update too large");output.write(buffer,0,n);}}
            }
        }
        for(String required:new String[]{"index.html","online.js","runtime-config.js"})if(!new File(stage,required).isFile())throw new Exception("Incomplete update");
        synchronized(this){
            if(next<=version()){remove(stage);archive.delete();return null;}
            File target=new File(root,Integer.toString(next));if(target.exists())remove(target);if(!stage.renameTo(target))throw new Exception("Cannot finalize update");archive.delete();return target;
        }
    }
    private HttpURLConnection connection(URL initial)throws Exception{
        URL url=initial;for(int i=0;i<4;i++){
            if(!"https".equals(url.getProtocol())||!BuildConfig.API_HOST.equals(url.getHost())||(url.getPort()!=-1&&url.getPort()!=443)||url.getUserInfo()!=null)throw new Exception("Invalid update origin");
            HttpURLConnection connection=(HttpURLConnection)url.openConnection();connection.setConnectTimeout(15000);connection.setReadTimeout(30000);connection.setInstanceFollowRedirects(false);connection.setRequestProperty("Cache-Control","no-cache");
            int status=connection.getResponseCode();if(status==301||status==302||status==307||status==308){String location=connection.getHeaderField("Location");connection.disconnect();url=new URL(url,location);continue;}return connection;
        }throw new Exception("Too many redirects");
    }
    private static byte[] read(InputStream stream,int limit)throws Exception{ByteArrayOutputStream output=new ByteArrayOutputStream();byte[] bytes=new byte[8192];int n;while((n=stream.read(bytes))!=-1){if(output.size()+n>limit)throw new Exception("Response too large");output.write(bytes,0,n);}return output.toByteArray();}
    private void remove(File file)throws Exception{if(!file.getCanonicalFile().toPath().startsWith(root.getCanonicalFile().toPath())||file.getCanonicalFile().equals(root.getCanonicalFile()))throw new Exception("Unsafe deletion");File[] children=file.listFiles();if(children!=null)for(File child:children)remove(child);if(!file.delete()&&file.exists())throw new Exception("Cannot remove staged update");}
    void close(){worker.shutdownNow();}
}
