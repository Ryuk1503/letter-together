package com.lettertogether.app;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.os.Build;
import androidx.core.app.NotificationCompat;
import androidx.core.app.NotificationManagerCompat;
import com.google.firebase.FirebaseApp;
import com.google.firebase.messaging.FirebaseMessaging;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import javax.net.ssl.HttpsURLConnection;
import org.json.JSONObject;

final class PushNotifications {
    static final int PERMISSION_REQUEST=52;
    private static final ExecutorService IO=Executors.newSingleThreadExecutor();
    private static boolean prompting;
    private static SharedPreferences prefs(Context context){return context.getSharedPreferences("mail-notifications",Context.MODE_PRIVATE);}
    static boolean configured(Context context){return !FirebaseApp.getApps(context).isEmpty();}
    static boolean allowed(Context context){return (Build.VERSION.SDK_INT<33||context.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)==PackageManager.PERMISSION_GRANTED)&&NotificationManagerCompat.from(context).areNotificationsEnabled();}
    static void channel(Context context){
        NotificationChannel channel=new NotificationChannel("incoming_letters","Thư mới",NotificationManager.IMPORTANCE_DEFAULT);
        channel.setDescription("Thông báo khi bạn nhận được thư mới");
        context.getSystemService(NotificationManager.class).createNotificationChannel(channel);
    }
    static void session(Activity activity,String key){
        if(!key.matches("[A-Za-z0-9_-]{43,128}"))return;
        SharedPreferences p=prefs(activity);
        String old=p.getString("key","");
        if(!old.equals(key)&&!old.isEmpty())register(activity,false);
        p.edit().putString("key",key).apply();
        if(!configured(activity))return;
        channel(activity);
        if(allowed(activity)&&p.getBoolean("consent",false)){enable(activity);return;}
        if(p.getInt("prompt_version",0)<BuildConfig.VERSION_CODE){
            p.edit().putInt("prompt_version",BuildConfig.VERSION_CODE).apply();
            request(activity);return;
        }
        register(activity,false);
    }
    static void request(Activity activity){
        if(prompting||activity.isFinishing())return;
        prompting=true;
        new AlertDialog.Builder(activity).setTitle("Nhận thông báo thư mới?")
            .setMessage("Cho phép letter together báo khi có thư gửi đến bạn, kể cả khi bạn đang đóng app.")
            .setNegativeButton("để sau",(dialog,which)->{prefs(activity).edit().putBoolean("asked",true).putBoolean("consent",false).apply();resume(activity);})
            .setPositiveButton("cho phép",(dialog,which)->{
                prefs(activity).edit().putBoolean("asked",true).putBoolean("consent",true).apply();
                if(Build.VERSION.SDK_INT>=33&&activity.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)!=PackageManager.PERMISSION_GRANTED){
                    if(prefs(activity).getBoolean("os-requested",false)&&!activity.shouldShowRequestPermissionRationale(Manifest.permission.POST_NOTIFICATIONS))
                        activity.startActivity(new Intent(android.provider.Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(android.provider.Settings.EXTRA_APP_PACKAGE,activity.getPackageName()));
                    else {prefs(activity).edit().putBoolean("os-requested",true).apply();activity.requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS},PERMISSION_REQUEST);}
                }
                else if(allowed(activity))enable(activity);
                else activity.startActivity(new Intent(android.provider.Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(android.provider.Settings.EXTRA_APP_PACKAGE,activity.getPackageName()));
            }).setOnDismissListener(dialog->prompting=false).show();
    }
    static void enable(Context context){
        if(!configured(context)||!allowed(context)||!prefs(context).getBoolean("consent",false))return;
        channel(context);
        FirebaseMessaging.getInstance().setAutoInitEnabled(true);
        FirebaseMessaging.getInstance().getToken().addOnSuccessListener(value->token(context,value));
    }
    static void token(Context context,String token){
        prefs(context).edit().putString("token",token).apply();
        if(allowed(context)&&prefs(context).getBoolean("consent",false))register(context,true);
    }
    static void resume(Context context){
        if(!configured(context))return;
        if(allowed(context)&&prefs(context).getBoolean("consent",false)&&!prefs(context).getString("key","").isEmpty())enable(context);
        else {FirebaseMessaging.getInstance().setAutoInitEnabled(false);register(context,false);}
    }
    private static void register(Context context,boolean enabled){
        SharedPreferences p=prefs(context);String key=p.getString("key",""),token=p.getString("token","");
        if(key.isEmpty()||token.isEmpty())return;
        IO.execute(()->{
            HttpsURLConnection connection=null;
            try{
                connection=(HttpsURLConnection)new URL("https://"+BuildConfig.API_HOST+"/api/push/devices").openConnection();
                connection.setInstanceFollowRedirects(false);connection.setConnectTimeout(10000);connection.setReadTimeout(10000);
                connection.setRequestMethod(enabled?"POST":"DELETE");connection.setRequestProperty("X-Device-Key",key);connection.setRequestProperty("Content-Type","application/json");connection.setDoOutput(true);
                byte[] data=new JSONObject().put("token",token).toString().getBytes(StandardCharsets.UTF_8);
                try(java.io.OutputStream stream=connection.getOutputStream()){stream.write(data);}
                connection.getResponseCode(); // Next session/resume retries registration on network failure.
            }catch(Exception ignored){}finally{if(connection!=null)connection.disconnect();}
        });
    }
    static void show(Context context,String id){show(context,id,null);}
    static void show(Context context,String id,String senderName){
        if(id==null||!id.matches("remote-[a-f0-9-]{36}")||!allowed(context)||!prefs(context).getBoolean("consent",false))return;
        channel(context);
        Intent intent=new Intent(context,MainActivity.class).putExtra("letterId",id).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent tap=PendingIntent.getActivity(context,id.hashCode(),intent,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
        String name=senderName==null||senderName.trim().isEmpty()?"một người bạn":senderName.trim();
        String body="một lá thư mới đang chờ được mở từ hộp thư của bạn.";
        android.app.Notification notification=new NotificationCompat.Builder(context,"incoming_letters")
            .setSmallIcon(R.drawable.ic_notification).setContentTitle("bạn có thư mới từ "+name)
            .setContentText(body).setStyle(new NotificationCompat.BigTextStyle().bigText(body)).setAutoCancel(true)
            .setContentIntent(tap).setVisibility(NotificationCompat.VISIBILITY_PRIVATE).build();
        context.getSystemService(NotificationManager.class).notify(id,0,notification);
    }
}
