package com.lettertogether.app;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import androidx.webkit.WebViewAssetLoader;
import androidx.webkit.WebViewCompat;
import androidx.webkit.WebViewFeature;
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.net.URLConnection;
import java.util.Collections;
import java.util.HashMap;
import org.json.JSONObject;

public final class MainActivity extends Activity {
    static final String ORIGIN = "https://appassets.androidplatform.net";
    private WebView web;
    private UpdateManager updates;
    private ValueCallback<Uri[]> fileCallback;
    private boolean firstCheck;
    private boolean updateCheckRunning,updateDownloading;
    private UpdateManager.Offer updateOffer;
    private boolean notificationSessionReady;
    private int loadGeneration;
    private final Handler handler = new Handler(Looper.getMainLooper());

    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        updates = new UpdateManager(this);
        updates.recoverUnconfirmed();
        web = new WebView(this);
        web.setBackgroundColor(Color.rgb(248,244,236));
        FrameLayout content = new FrameLayout(this);
        content.addView(web, new FrameLayout.LayoutParams(-1, -1));
        setContentView(content);
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        ViewCompat.setOnApplyWindowInsetsListener(content, (view, insets) -> {
            // Transient bars overlay the app; only cutouts and the keyboard reserve space.
            Insets safe = insets.getInsets(WindowInsetsCompat.Type.displayCutout());
            Insets keyboard = insets.getInsets(WindowInsetsCompat.Type.ime());
            view.setPadding(safe.left, safe.top, safe.right, Math.max(safe.bottom, keyboard.bottom));
            return WindowInsetsCompat.CONSUMED;
        });
        hideSystemBars();
        ViewCompat.requestApplyInsets(content);
        WebSettings settings = web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(true);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        WebView.setWebContentsDebuggingEnabled(BuildConfig.DEBUG);
        WebViewAssetLoader loader = new WebViewAssetLoader.Builder().addPathHandler("/app/", this::asset).build();
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                return loader.shouldInterceptRequest(request.getUrl());
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if ("https".equals(uri.getScheme()) && "appassets.androidplatform.net".equals(uri.getHost()) && uri.getPath()!=null && uri.getPath().startsWith("/app/")) return false;
                if (request.isForMainFrame() && ("https".equals(uri.getScheme()) || "http".equals(uri.getScheme()))) {
                    try { startActivity(new Intent(Intent.ACTION_VIEW, uri)); } catch (Exception ignored) { }
                }
                return true;
            }
            @Override public void onPageFinished(WebView view, String url) {
                if (!WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER)) {
                    updates.ready(); // Old WebView still runs, but native updater requires a current WebView.
                }
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, FileChooserParams params) {
                if (fileCallback!=null) fileCallback.onReceiveValue(null);
                fileCallback=callback;
                Intent intent = new Intent(Intent.ACTION_GET_CONTENT);
                intent.setType("image/*");intent.addCategory(Intent.CATEGORY_OPENABLE);
                try { startActivityForResult(Intent.createChooser(intent,"Chọn ảnh đại diện"),41); }
                catch (Exception error) { fileCallback.onReceiveValue(null);fileCallback=null; }
                return true;
            }
        });
        if (WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER)) {
            WebViewCompat.addWebMessageListener(web,"LetterNative", Collections.singleton(ORIGIN), (view,message,origin,mainFrame,reply) -> {
                if (!mainFrame || !ORIGIN.equals(origin.toString())) return;
                String value=message.getData();
                if ("ready".equals(value)) {
                    updates.ready();
                    updateEvent("ready",null,0,0);
                    web.evaluateJavascript("window.dispatchEvent(new CustomEvent('letter-notification-available',{detail:"+PushNotifications.configured(this)+"}))",null);
                    if (!firstCheck) {firstCheck=true;handler.postDelayed(()->checkUpdates(false),3000);}
                } else if ("check-update".equals(value)) checkUpdates(true);
                else if (value!=null&&value.startsWith("install-update:")) {
                    try{installUpdate(Integer.parseInt(value.substring("install-update:".length())));}catch(NumberFormatException ignored){}
                }
                else if (value!=null&&value.startsWith("notification-session:")) {
                    notificationSessionReady=true;
                    PushNotifications.session(this,value.substring("notification-session:".length()));
                    openNotification();
                }
                else if ("notification-settings".equals(value)&&PushNotifications.configured(this)) PushNotifications.request(this);
                else if ("theme:dark".equals(value)) setBars(false);
                else if ("theme:light".equals(value)) setBars(true);
            });
        }
        if (Build.VERSION.SDK_INT>=33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(0,this::back);
        loadApp();
    }

    private WebResourceResponse asset(String path) {
        try {
            if(path.startsWith("/") || path.contains("\\") || path.contains("..")) return null;
            InputStream stream;
            File active=updates.activeDirectory();
            if(active!=null) {
                File file=new File(active,path).getCanonicalFile();
                if(!file.toPath().startsWith(active.getCanonicalFile().toPath())||!file.isFile()) return missing();
                stream=new FileInputStream(file);
            } else stream=getAssets().open("web/"+path);
            String mime=URLConnection.guessContentTypeFromName(path);
            if(path.endsWith(".js"))mime="application/javascript";
            if(path.endsWith(".ttf"))mime="font/ttf";
            if(mime==null)mime="application/octet-stream";
            HashMap<String,String> headers=new HashMap<>();headers.put("Cache-Control","no-store");headers.put("X-Content-Type-Options","nosniff");
            headers.put("Referrer-Policy","strict-origin-when-cross-origin");
            headers.put("Content-Security-Policy","default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self'; connect-src https://"+BuildConfig.API_HOST+"; object-src 'none'; base-uri 'none'; frame-src 'none'");
            return new WebResourceResponse(mime,"UTF-8",200,"OK",headers,stream);
        } catch(Exception error) {return missing();}
    }
    private WebResourceResponse missing(){return new WebResourceResponse("text/plain","UTF-8",404,"Not found",Collections.emptyMap(),new java.io.ByteArrayInputStream(new byte[0]));}
    private void loadApp() {
        notificationSessionReady=false;
        int generation=++loadGeneration;
        web.loadUrl(ORIGIN+"/app/index.html?web="+updates.version());
        handler.postDelayed(()->{if(generation==loadGeneration&&updates.rollbackIfUnready()){web.stopLoading();loadApp();}},15000);
    }
    private void setBars(boolean light) {
        web.setBackgroundColor(light?Color.rgb(248,244,236):Color.rgb(37,35,30));
        WindowInsetsControllerCompat controller=WindowCompat.getInsetsController(getWindow(),web);
        controller.setAppearanceLightStatusBars(light);
        controller.setAppearanceLightNavigationBars(light);
    }
    private void hideSystemBars() {
        WindowInsetsControllerCompat controller=WindowCompat.getInsetsController(getWindow(),web);
        controller.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        controller.hide(WindowInsetsCompat.Type.systemBars());
    }
    @Override public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if(hasFocus && web!=null)hideSystemBars();
    }
    private void updateEvent(String phase,String message,long loaded,long total) {
        if(isFinishing()||isDestroyed())return;
        try{
            JSONObject data=new JSONObject();data.put("phase",phase);data.put("nativeVersion",BuildConfig.VERSION_CODE);data.put("webVersion",updates.version());
            if(message!=null)data.put("message",message);
            if(total>0){data.put("loaded",loaded);data.put("total",total);}
            if(updateOffer!=null){data.put("version",updateOffer.version);data.put("size",updateOffer.downloadSize(updates.version()));data.put("nativeRequired",updateOffer.minNative>BuildConfig.VERSION_CODE);data.put("apkUrl","https://"+BuildConfig.API_HOST+"/updates/letter-together-0.1.0.apk");}
            web.evaluateJavascript("window.dispatchEvent(new CustomEvent('letter-update-state',{detail:"+data+"}))",null);
        }catch(Exception ignored){}
    }
    private void checkUpdates(boolean manual) {
        if(updateDownloading){updateEvent("busy",null,0,0);return;}
        if(updateCheckRunning)return;
        updateCheckRunning=true;updateEvent("checking",null,0,0);
        updates.check((result,error)->runOnUiThread(()->{
            updateCheckRunning=false;if(isFinishing()||isDestroyed())return;
            if(error!=null){updateEvent("check-error","Chưa kiểm tra được bản cập nhật. Thử lại nhé.",0,0);return;}
            updateOffer=result;updateEvent(result==null?"current":"available",null,0,0);
        }));
    }
    private void installUpdate(int version) {
        if(updateDownloading||updateOffer==null||updateOffer.version!=version)return;
        final UpdateManager.Offer offer=updateOffer;
        if(offer.minNative>BuildConfig.VERSION_CODE){updateEvent("available",null,0,0);return;}
        updateDownloading=true;updateEvent("downloading",null,0,offer.downloadSize(updates.version()));
        updates.download(offer,new UpdateManager.DownloadCallback(){
            @Override public void progress(String phase,long loaded,long total){runOnUiThread(()->updateEvent(phase,null,loaded,total));}
            @Override public void complete(File directory,Exception error){runOnUiThread(()->{
                if(isFinishing()||isDestroyed())return;
                if(error!=null){updateDownloading=false;updateEvent("download-error","Chưa tải được bản cập nhật. Bấm thử lại nhé.",0,0);return;}
                if(directory==null){updateDownloading=false;updateOffer=null;updateEvent("current",null,0,0);return;}
                updateEvent("installing",null,offer.size,offer.size);
                web.evaluateJavascript("if(typeof saveDraft==='function')saveDraft()",ignored->{
                    try{updates.activate(directory);updateOffer=null;updateDownloading=false;loadApp();}
                    catch(Exception failure){updateDownloading=false;updateEvent("download-error","Chưa áp dụng được bản cập nhật. Thử lại nhé.",0,0);}
                });
            });}
        });
    }
    private void back(){web.evaluateJavascript("typeof handleNativeBack==='function'&&handleNativeBack()",result->{if(!"true".equals(result))finish();});}
    private void openNotification(){
        if(!notificationSessionReady)return;
        String id=getIntent().getStringExtra("letterId");
        if(id==null||!id.matches("remote-[a-f0-9-]{36}"))return;
        getIntent().removeExtra("letterId");
        web.evaluateJavascript("window.dispatchEvent(new CustomEvent('letter-open',{detail:"+JSONObject.quote(id)+"}))",null);
    }
    @Override protected void onNewIntent(Intent intent){super.onNewIntent(intent);setIntent(intent);openNotification();}
    @Override protected void onResume(){super.onResume();if(web!=null)web.onResume();PushNotifications.resume(this);}
    @Override protected void onPause(){
        if(web!=null){web.onPause();}
        super.onPause();
    }
    @Override public void onRequestPermissionsResult(int request,String[] permissions,int[] results){
        super.onRequestPermissionsResult(request,permissions,results);
        if(request==PushNotifications.PERMISSION_REQUEST)PushNotifications.resume(this);
    }
    @Override public void onBackPressed(){back();}
    @Override protected void onActivityResult(int request,int result,Intent data){super.onActivityResult(request,result,data);if(request==41&&fileCallback!=null){fileCallback.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(result,data));fileCallback=null;}}
    @Override protected void onDestroy(){handler.removeCallbacksAndMessages(null);updates.close();if(fileCallback!=null)fileCallback.onReceiveValue(null);web.destroy();super.onDestroy();}
}
