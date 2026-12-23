package com.lettertogether.app;

import android.content.Context;
import android.content.SharedPreferences;
import android.util.Base64;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.IOException;
import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.util.Iterator;
import java.util.ArrayList;
import java.util.List;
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
    interface CheckCallback { void complete(Offer offer,Exception error); }
    interface DownloadCallback { void progress(String phase,long loaded,long total); void complete(File directory,Exception error); }
    static final class Transfer {
        final int from;final long size;final String sha256,url;
        Transfer(JSONObject value,int from)throws Exception{
            this.from=from;size=value.getLong("size");sha256=value.getString("sha256");url=value.getString("url");
            if(size<=0||size>30L*1024*1024||!sha256.matches("[a-f0-9]{64}"))throw new Exception("Invalid transfer metadata");
        }
    }
    static final class Offer {
        final int version,minNative;final long size;final String sha256,url;
        final Transfer full;final List<Transfer> deltas=new ArrayList<>();final JSONObject files;
        Offer(JSONObject manifest)throws Exception {
            version=manifest.getInt("version");minNative=manifest.getInt("minNative");full=new Transfer(manifest,-1);size=full.size;sha256=full.sha256;url=full.url;
            if(version<1||minNative<1)throw new Exception("Invalid update version");
            files=manifest.optJSONObject("files");
            if(files!=null){
                if(files.length()>256)throw new Exception("Too many update files");
                for(Iterator<String> names=files.keys();names.hasNext();){String name=names.next();validateName(name);if(!files.getString(name).matches("[a-f0-9]{64}"))throw new Exception("Invalid file checksum");}
                for(String required:new String[]{"index.html","online.js","runtime-config.js"})if(!files.has(required))throw new Exception("Incomplete file manifest");
            }
            org.json.JSONArray patches=manifest.optJSONArray("deltas");
            if(patches!=null){
                if(files==null||patches.length()>4)throw new Exception("Invalid delta manifest");
                for(int i=0;i<patches.length();i++){
                    JSONObject patch=patches.getJSONObject(i);int from=patch.getInt("from");
                    if(from<1||from>=version)throw new Exception("Invalid delta base");deltas.add(new Transfer(patch,from));
                }
            }
        }
        Transfer deltaFor(int base){for(Transfer delta:deltas)if(delta.from==base&&delta.size<size)return delta;return null;}
        long downloadSize(int base){Transfer delta=deltaFor(base);return delta==null?size:delta.size;}
    }
    private final Context context;
    private final SharedPreferences prefs;
    private final File root;
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private final int bundledVersion;
    private boolean checking,downloading;
    private final List<CheckCallback> checks=new ArrayList<>();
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
    synchronized void check(CheckCallback callback){
        checks.add(callback);if(checking)return;checking=true;
        worker.execute(()->{
            Offer result=null;Exception error=null;
            try{result=discover();}catch(Exception failure){error=failure;}
            List<CheckCallback> callbacks;synchronized(this){checking=false;callbacks=new ArrayList<>(checks);checks.clear();}
            for(CheckCallback listener:callbacks)listener.complete(result,error);
        });
    }
    synchronized void download(Offer offer,DownloadCallback callback){
        if(downloading){callback.complete(null,new IllegalStateException("Download in progress"));return;}downloading=true;
        worker.execute(()->{
            File result=null;Exception error=null;
            try{result=downloadBundle(offer,callback);}catch(Exception failure){error=failure;}
            synchronized(this){downloading=false;}callback.complete(result,error);
        });
    }
    private Offer discover()throws Exception{
        for(int attempt=0;;attempt++)try{return readManifest();}
        catch(IOException transientFailure){if(attempt>=1||Thread.currentThread().isInterrupted())throw transientFailure;Thread.sleep(500);}
    }
    private Offer readManifest()throws Exception{
        HttpURLConnection connection=connection(new URL("https://"+BuildConfig.API_HOST+"/updates/manifest.json"),true);
        if(connection.getResponseCode()==404){connection.disconnect();return null;}
        byte[] envelope;try(InputStream stream=connection.getInputStream()){envelope=read(stream,65536);}finally{connection.disconnect();}
        return verifyOffer(envelope);
    }
    Offer verifyOffer(byte[] envelope)throws Exception{
        JSONObject signed=new JSONObject(new String(envelope,StandardCharsets.UTF_8));byte[] payload=Base64.decode(signed.getString("payload"),Base64.DEFAULT);
        byte[] signature=Base64.decode(signed.getString("signature"),Base64.DEFAULT),keyBytes;
        try(InputStream stream=context.getAssets().open("update-public-key.txt")){keyBytes=Base64.decode(new String(read(stream,4096),StandardCharsets.UTF_8).trim(),Base64.DEFAULT);}
        Signature verifier=Signature.getInstance("SHA256withECDSA");verifier.initVerify(KeyFactory.getInstance("EC").generatePublic(new X509EncodedKeySpec(keyBytes)));verifier.update(payload);
        if(!verifier.verify(signature))throw new Exception("Untrusted update signature");
        Offer offer=new Offer(new JSONObject(new String(payload,StandardCharsets.UTF_8)));
        validateOrigin(new URL(offer.url));for(Transfer delta:offer.deltas)validateOrigin(new URL(delta.url));
        return offer.version<=version()||offer.version==prefs.getInt("rejected",-1)?null:offer;
    }
    private File downloadBundle(Offer offer,DownloadCallback callback)throws Exception{
        if(offer.minNative>BuildConfig.VERSION_CODE)throw new Exception("Native update required");
        Transfer delta=offer.deltaFor(version());
        if(delta!=null)try{return prepareBundle(offer,delta,callback);}
        catch(Exception failure){
            if(Thread.currentThread().isInterrupted())throw failure;
            callback.progress("fallback",0,offer.size);
        }
        return prepareBundle(offer,offer.full,callback);
    }
    private File prepareBundle(Offer offer,Transfer transfer,DownloadCallback callback)throws Exception{
        final int next=offer.version;File archive=new File(root,"download.zip"),stage=new File(root,"pending-"+next);
        try {
            downloadArchive(transfer,archive,callback);
            if(stage.exists())remove(stage);if(!stage.mkdir())throw new Exception("Cannot stage update");
            long expanded=0;int entries=0;byte[] buffer=new byte[65536];
            try(ZipInputStream zip=new ZipInputStream(new BufferedInputStream(new FileInputStream(archive)))){
                ZipEntry entry;
                while((entry=zip.getNextEntry())!=null){
                    String name=entry.getName();if(++entries>256)throw new Exception("Too many archive entries");
                    if(entry.isDirectory())throw new Exception("Unexpected archive directory");validateName(name);
                    if(offer.files!=null&&!offer.files.has(name))throw new Exception("Unexpected update file");
                    File target=new File(stage,name).getCanonicalFile();if(!target.toPath().startsWith(stage.getCanonicalFile().toPath()))throw new Exception("Unsafe update path");
                    target.getParentFile().mkdirs();
                    try(BufferedOutputStream output=new BufferedOutputStream(new FileOutputStream(target))){
                        int n;while((n=zip.read(buffer))!=-1){expanded+=n;if(expanded>80L*1024*1024)throw new Exception("Expanded update too large");output.write(buffer,0,n);}
                    }
                }
            }
            if(transfer.from>0){
                if(version()!=transfer.from)throw new Exception("Delta base changed");
                File base=activeDirectory();
                for(Iterator<String> names=offer.files.keys();names.hasNext();){
                    String name=names.next();File target=new File(stage,name);if(target.exists())continue;
                    // Copy only files listed in the signed manifest; obsolete files disappear.
                    target.getParentFile().mkdirs();
                    try(InputStream input=base==null?context.getAssets().open("web/"+name):new BufferedInputStream(new FileInputStream(new File(base,name)));
                        BufferedOutputStream output=new BufferedOutputStream(new FileOutputStream(target))){
                        int n;while((n=input.read(buffer))!=-1){expanded+=n;if(expanded>80L*1024*1024)throw new Exception("Expanded update too large");output.write(buffer,0,n);}
                    }
                }
            }
            for(String required:new String[]{"index.html","online.js","runtime-config.js"})if(!new File(stage,required).isFile())throw new Exception("Incomplete update");
            if(offer.files!=null)for(Iterator<String> names=offer.files.keys();names.hasNext();){
                String name=names.next();File file=new File(stage,name);MessageDigest hash=MessageDigest.getInstance("SHA-256");
                try(InputStream input=new BufferedInputStream(new FileInputStream(file))){int n;while((n=input.read(buffer))!=-1)hash.update(buffer,0,n);}
                if(!hex(hash.digest()).equals(offer.files.getString(name)))throw new Exception("File checksum mismatch");
            }
            synchronized(this){
                if(next<=version())return null;
                File target=new File(root,Integer.toString(next));if(target.exists())remove(target);if(!stage.renameTo(target))throw new Exception("Cannot finalize update");return target;
            }
        }finally{archive.delete();if(stage.exists())remove(stage);}
    }
    private void downloadArchive(Transfer transfer,File archive,DownloadCallback callback)throws Exception{
        for(int attempt=0;;attempt++)try{
            HttpURLConnection connection=connection(new URL(transfer.url),false);long count=0;int lastPercent=-1;
            MessageDigest digest=MessageDigest.getInstance("SHA-256");callback.progress("downloading",0,transfer.size);
            try(InputStream in=new BufferedInputStream(connection.getInputStream());BufferedOutputStream out=new BufferedOutputStream(new FileOutputStream(archive))){
                byte[] buffer=new byte[65536];int n;
                while((n=in.read(buffer))!=-1){
                    if(Thread.currentThread().isInterrupted())throw new IOException("Download cancelled");
                    count+=n;if(count>transfer.size)throw new Exception("Update size mismatch");digest.update(buffer,0,n);out.write(buffer,0,n);
                    int percent=(int)(count*100/transfer.size);if(percent!=lastPercent){lastPercent=percent;callback.progress("downloading",count,transfer.size);}
                }
            }finally{connection.disconnect();}
            callback.progress("verifying",count,transfer.size);
            if(count!=transfer.size)throw new IOException("Incomplete update download");
            if(!hex(digest.digest()).equals(transfer.sha256))throw new Exception("Update checksum mismatch");return;
        }catch(IOException transientFailure){if(attempt>=1||Thread.currentThread().isInterrupted())throw transientFailure;Thread.sleep(500);}
    }
    private static String hex(byte[] bytes){StringBuilder result=new StringBuilder();String digits="0123456789abcdef";for(byte value:bytes){result.append(digits.charAt((value&255)>>>4));result.append(digits.charAt(value&15));}return result.toString();}
    private static void validateName(String name)throws Exception{
        if(name.isEmpty()||name.startsWith("/")||name.contains("\\")||name.contains(".."))throw new Exception("Invalid update path");
        if(!name.equals("index.html")&&!name.equals("online.js")&&!name.equals("runtime-config.js")&&!name.startsWith("fonts/")&&!name.startsWith("assets/"))throw new Exception("Unexpected update file");
    }
    private void validateOrigin(URL url)throws Exception{
        if(!"https".equals(url.getProtocol())||!BuildConfig.API_HOST.equals(url.getHost())||(url.getPort()!=-1&&url.getPort()!=443)||url.getUserInfo()!=null)throw new Exception("Invalid update origin");
    }
    private HttpURLConnection connection(URL initial,boolean metadata)throws Exception{
        URL url=initial;for(int i=0;i<4;i++){
            validateOrigin(url);
            HttpURLConnection connection=(HttpURLConnection)url.openConnection();connection.setConnectTimeout(metadata?8000:15000);connection.setReadTimeout(metadata?10000:30000);connection.setUseCaches(false);connection.setRequestProperty("Accept-Encoding","identity");connection.setInstanceFollowRedirects(false);connection.setRequestProperty("Cache-Control","no-cache");
            int status=connection.getResponseCode();if(status==301||status==302||status==307||status==308){String location=connection.getHeaderField("Location");connection.disconnect();url=new URL(url,location);continue;}return connection;
        }throw new Exception("Too many redirects");
    }
    private static byte[] read(InputStream stream,int limit)throws Exception{ByteArrayOutputStream output=new ByteArrayOutputStream();byte[] bytes=new byte[8192];int n;while((n=stream.read(bytes))!=-1){if(output.size()+n>limit)throw new Exception("Response too large");output.write(bytes,0,n);}return output.toByteArray();}
    private void remove(File file)throws Exception{if(!file.getCanonicalFile().toPath().startsWith(root.getCanonicalFile().toPath())||file.getCanonicalFile().equals(root.getCanonicalFile()))throw new Exception("Unsafe deletion");File[] children=file.listFiles();if(children!=null)for(File child:children)remove(child);if(!file.delete()&&file.exists())throw new Exception("Cannot remove staged update");}
    void close(){worker.shutdownNow();}
}
