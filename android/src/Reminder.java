package com.shirroow.waqt;
import android.app.*;
import android.content.*;
import android.os.Build;
import java.time.*;
import java.util.*;
import org.json.*;

public class Reminder extends BroadcastReceiver {
    static SharedPreferences prefs(Context c){return c.getSharedPreferences("Waqt",0);}
    static final int FLAGS=PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT;
    static final String CHANNEL="waqt-reminders";
    static JSONObject config(Context c){
        try{return new JSONObject(prefs(c).getString("settings","{}"));}catch(Exception ex){return new JSONObject();}
    }
    static long[] day(Context c,LocalDate date,JSONObject cfg) throws Exception {
        ZoneId zone=ZoneId.of(cfg.getString("zone"));
        if(cfg.optBoolean("online")){
            String cached=prefs(c).getString(date.toString(),null);
            if(cached!=null){
                JSONObject saved=new JSONObject(cached);
                if(saved.getString("location").equals(key(cfg))){
                    JSONArray arr=saved.getJSONArray("times");
                    long[] times=new long[5];for(int n=0;n<5;n++)times[n]=arr.getLong(n);return times;
                }
            }
        }
        return Times.local(date,cfg.getDouble("lat"),cfg.getDouble("lon"),zone);
    }
    static String key(JSONObject cfg){return cfg.optString("lat")+","+cfg.optString("lon")+","+cfg.optString("zone");}
    static boolean allowed(Context c){return c.getSystemService(NotificationManager.class).areNotificationsEnabled();}
    static boolean exact(Context c){return Build.VERSION.SDK_INT<31||c.getSystemService(AlarmManager.class).canScheduleExactAlarms();}
    static synchronized void schedule(Context c){
        AlarmManager alarms=c.getSystemService(AlarmManager.class);
        JSONObject cfg=config(c);
        Intent intent=new Intent(c,Reminder.class).setAction("prayer");
        alarms.cancel(PendingIntent.getBroadcast(c,1,intent,FLAGS));
        if(!cfg.optBoolean("notify")||!allowed(c))return;
        try{
            LocalDate d=LocalDate.now(ZoneId.of(cfg.getString("zone")));
            for(int offset=-1;offset<=2;offset++){
                long[] ts=day(c,d.plusDays(offset),cfg);
                if(ts==null)continue;
                for(int i=0;i<5;i++){
                    long t=ts[i];
                    if(t<=System.currentTimeMillis()||Math.abs(t-prefs(c).getLong("last",0))<300000)continue;
                    intent.putExtra("index",i).putExtra("time",t);
                    PendingIntent p=PendingIntent.getBroadcast(c,1,intent,FLAGS);
                    if(exact(c))alarms.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,t,p);
                    else alarms.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,t,p);
                    return;
                }
            }
        }catch(Exception ex){android.util.Log.w("Waqt","Could not set alarm",ex);}
    }
    public void onReceive(Context c,Intent i){
        if("prayer".equals(i.getAction())&&allowed(c)&&config(c).optBoolean("notify")){
            long t=i.getLongExtra("time",0);
            int n=i.getIntExtra("index",-1);
            if(n>=0&&n<5&&Math.abs(System.currentTimeMillis()-t)<900000){
                prefs(c).edit().putLong("last",t).apply();
                if(config(c).optBoolean("sound")&&exact(c)){
                    try{c.startForegroundService(new Intent(c,Adhan.class).putExtra("index",n));}
                    catch(RuntimeException ex){Adhan.banner(c,n);}
                }else Adhan.banner(c,n);
            }
        }
        schedule(c);
    }
}
