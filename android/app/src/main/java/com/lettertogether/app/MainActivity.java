package com.lettertogether.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import android.view.WindowInsets;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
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
    private boolean updateDialogShowing;
    private int loadGeneration;
    private final Handler handler = new Handler(Looper.getMainLooper());

    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        updates = new UpdateManager(this);
        updates.recoverUnconfirmed();
        web = new WebView(this);
        web.setBackgroundColor(Color.rgb(248,244,236));
        setContentView(web);
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(false);
            web.setOnApplyWindowInsetsListener((view, insets) -> {
                android.graphics.Insets bars = insets.getInsets(WindowInsets.Type.systemBars());
                android.graphics.Insets keyboard = insets.getInsets(WindowInsets.Type.ime());
                view.setPadding(bars.left, bars.top, bars.right, Math.max(bars.bottom, keyboard.bottom));
                return WindowInsets.CONSUMED;
            });
        }
        WebSettings settings = web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(true);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setMediaPlaybackRequiresUserGesture(true);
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
                    if (!firstCheck) {firstCheck=true;handler.postDelayed(()->checkUpdates(false),3000);}
                } else if ("check-update".equals(value)) checkUpdates(true);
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
            headers.put("Content-Security-Policy","default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self'; connect-src https://"+BuildConfig.API_HOST+"; object-src 'none'; base-uri 'none'; frame-src 'none'");
            return new WebResourceResponse(mime,"UTF-8",200,"OK",headers,stream);
        } catch(Exception error) {return missing();}
    }
    private WebResourceResponse missing(){return new WebResourceResponse("text/plain","UTF-8",404,"Not found",Collections.emptyMap(),new java.io.ByteArrayInputStream(new byte[0]));}
    private void loadApp() {
        int generation=++loadGeneration;
        web.loadUrl(ORIGIN+"/app/index.html?web="+updates.version());
        handler.postDelayed(()->{if(generation==loadGeneration&&updates.rollbackIfUnready()){web.stopLoading();loadApp();}},15000);
    }
    private void setBars(boolean light) {
        web.setBackgroundColor(light?Color.rgb(248,244,236):Color.rgb(37,35,30));
        if(Build.VERSION.SDK_INT>=30) { android.view.WindowInsetsController controller=getWindow().getInsetsController();if(controller!=null)controller.setSystemBarsAppearance(light?24:0,24); }
        else web.setSystemUiVisibility(light?View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR:0);
    }
    private void event(String text){web.evaluateJavascript("window.dispatchEvent(new CustomEvent('letter-update',{detail:"+JSONObject.quote(text)+"}))",null);}
    private void checkUpdates(boolean manual) {
        if(updateDialogShowing)return;
        if (manual)event("Đang kiểm tra cập nhật…");
        updates.check((result,error)->runOnUiThread(()->{
            if(isFinishing()||isDestroyed())return;
            if(error!=null){if(manual)event("Chưa kiểm tra được cập nhật. Thử lại sau nhé.");return;}
            if(result==null){if(manual)event("Bạn đang dùng phiên bản mới nhất.");return;}
            if(updateDialogShowing)return;
            updateDialogShowing=true;
            new AlertDialog.Builder(this).setTitle("Có bản cập nhật mới")
                .setMessage("Giao diện mới đã sẵn sàng. Cập nhật ngay trong app và giữ nguyên thư của bạn.")
                .setNegativeButton("để sau",(dialog,which)->event("Bạn có thể cập nhật lại trong mục tôi."))
                .setPositiveButton("cập nhật",(dialog,which)->{
                    event("Đang cập nhật…");
                    web.evaluateJavascript("if(typeof saveDraft==='function')saveDraft()",ignored->{
                        try{updates.activate(result);loadApp();}catch(Exception failure){event("Chưa áp dụng được bản cập nhật.");}
                    });
                }).setOnDismissListener(dialog->updateDialogShowing=false).show();
        }));
    }
    private void back(){web.evaluateJavascript("typeof handleNativeBack==='function'&&handleNativeBack()",result->{if(!"true".equals(result))finish();});}
    @Override public void onBackPressed(){back();}
    @Override protected void onActivityResult(int request,int result,Intent data){super.onActivityResult(request,result,data);if(request==41&&fileCallback!=null){fileCallback.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(result,data));fileCallback=null;}}
    @Override protected void onDestroy(){handler.removeCallbacksAndMessages(null);updates.close();if(fileCallback!=null)fileCallback.onReceiveValue(null);web.destroy();super.onDestroy();}
}
