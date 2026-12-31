package com.shirroow.waqt;
import android.app.*;
import android.os.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.webkit.*;
import android.net.Uri;
import android.view.*;
import android.provider.Settings;
import android.graphics.Color;
import java.util.*;
import java.io.*;
import java.net.*;
import java.time.*;
import java.time.format.*;
import java.util.concurrent.*;
import org.json.*;

public class Main extends Activity {
    private static final String ORIGIN="https://appassets.androidplatform.net/";
    WebView view;
    ExecutorService worker=Executors.newSingleThreadExecutor();
    volatile int generation;
    boolean ready;
    private static String mime(String file){
        if(file.endsWith(".html"))return "text/html";
        if(file.endsWith(".css"))return "text/css";
        if(file.endsWith(".js"))return "application/javascript";
        if(file.endsWith(".png"))return "image/png";
        if(file.endsWith(".ttf"))return "font/ttf";
        return "application/json";
    }
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        getWindow().setStatusBarColor(0xff0a0c18);
        getWindow().setNavigationBarColor(0xff0a0c18);
        view=new WebView(this);view.setBackgroundColor(0xff0a0c18);
        if(Build.VERSION.SDK_INT>=35)view.setOnApplyWindowInsetsListener((v,insets)->{
            android.graphics.Insets bars=insets.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());
            v.setPadding(bars.left,bars.top,bars.right,bars.bottom);return insets;
        });
        WebSettings ws=view.getSettings();ws.setJavaScriptEnabled(true);ws.setDomStorageEnabled(true);
        ws.setAllowFileAccess(false);ws.setAllowContentAccess(false);
        ws.setMediaPlaybackRequiresUserGesture(false);
        view.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){return true;}
            @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest r){
                String url=r.getUrl().toString();
                if(url.startsWith("https://cdn.mp3quran.net/audio/mishary-alafasy/r1/"))return null;
                if(url.startsWith(ORIGIN)){
                    String file=url.substring(ORIGIN.length());
                    if(file.matches("[a-zA-Z0-9_-]+\\.(html|json|css|js|png|ttf)"))try{
                        return new WebResourceResponse(mime(file),file.endsWith(".ttf")||file.endsWith(".png")?null:"UTF-8",getAssets().open(file));
                    }catch(Exception ignored){}
                }
                return new WebResourceResponse("text/plain","UTF-8",new ByteArrayInputStream(new byte[0]));
            }
            @Override public void onPageFinished(WebView v,String u){ready=true;}
        });
        view.addJavascriptInterface(new Bridge(),"Waqt");
        setContentView(view);view.loadUrl(ORIGIN+"index.html");
    }
    public void onBackPressed(){if(ready)view.evaluateJavascript("back()",null);else super.onBackPressed();}
    protected void onResume(){super.onResume();if(ready){view.evaluateJavascript("resumeApp()",null);Reminder.schedule(this);}}
    protected void onDestroy(){ready=false;generation++;worker.shutdownNow();view.destroy();super.onDestroy();}
    void send(String js){runOnUiThread(()->{if(!isDestroyed())view.evaluateJavascript(js,null);});}
    public void onRequestPermissionsResult(int request,String[] perms,int[] grants){
        super.onRequestPermissionsResult(request,perms,grants);Reminder.schedule(this);send("permissionState()");
    }
    final class Bridge {
        @JavascriptInterface public String settings(){return Reminder.config(Main.this).toString();}
        @JavascriptInterface public void minimize(){runOnUiThread(()->moveTaskToBack(true));}
        @JavascriptInterface public boolean exact(){return Reminder.exact(Main.this);}
        @JavascriptInterface public boolean allowed(){return Reminder.allowed(Main.this);}
        @JavascriptInterface public void manage(){
            runOnUiThread(()->{
                try{
                    if(!allowed())startActivity(new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE,getPackageName()));
                    else if(Build.VERSION.SDK_INT>=31&&!exact())startActivity(new Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM,Uri.parse("package:"+getPackageName())));
                }catch(Exception ignored){}
            });
        }
        @JavascriptInterface public void save(String json){
            try{
                JSONObject s=new JSONObject(json);
                if(Math.abs(s.getDouble("lat"))>90||Math.abs(s.getDouble("lon"))>180)return;
                ZoneId.of(s.getString("zone"));
                generation++;
                Reminder.prefs(Main.this).edit().putString("settings",s.toString()).apply();
                if(!s.optBoolean("notify")||!s.optBoolean("sound"))stopService(new Intent(Main.this,Adhan.class));
                if(Build.VERSION.SDK_INT>=33&&s.optBoolean("notify")&&!allowed())
                    runOnUiThread(()->requestPermissions(new String[]{android.Manifest.permission.POST_NOTIFICATIONS},10));
                Reminder.schedule(Main.this);
            }catch(Exception ignored){}
        }
        @JavascriptInterface public String times(){
            try{
                JSONObject cfg=Reminder.config(Main.this);
                LocalDate d=LocalDate.now(ZoneId.of(cfg.getString("zone")));
                JSONArray days=new JSONArray();
                for(int n=-1;n<=1;n++){
                    long[] times=Reminder.day(Main.this,d.plusDays(n),cfg);
                    if(times==null)return "{}";
                    days.put(new JSONArray(times));
                }
                return new JSONObject().put("days",days).put("date",d.toString()).put("qibla",Times.qibla(cfg.getDouble("lat"),cfg.getDouble("lon"))).toString();
            }catch(Exception ex){return "{}";}
        }
        @JavascriptInterface public void refresh(){
            final JSONObject cfg=Reminder.config(Main.this);
            if(!cfg.optBoolean("online"))return;
            final int token=++generation;
            worker.execute(()->{
                try{
                    ZoneId z=ZoneId.of(cfg.getString("zone"));
                    LocalDate d=LocalDate.now(z);
                    for(int n:new int[]{0,1,-1}){
                        if(token!=generation)return;
                        LocalDate target=d.plusDays(n);
                        JSONObject entry=Provider.fetch(cfg,target,z);
                        if(token!=generation)return;
                        Reminder.prefs(Main.this).edit().putString(target.toString(),entry.toString()).remove(d.minusDays(3).toString()).apply();
                        Reminder.schedule(Main.this);send("redraw()");
                    }
                }catch(Exception ignored){}
            });
        }
    }
}
