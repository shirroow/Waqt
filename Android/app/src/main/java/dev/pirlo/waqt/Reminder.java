package dev.pirlo.waqt;
import android.app.*;
import android.content.*;
import android.os.*;
import java.time.*;
import org.json.*;
public class Reminder extends BroadcastReceiver {
 static PendingIntent pending(Context c,String name){Intent i=new Intent(c,Reminder.class).putExtra("prayer",name);return PendingIntent.getBroadcast(c,1,i,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);}
 static void cancel(Context c){((AlarmManager)c.getSystemService(Context.ALARM_SERVICE)).cancel(pending(c,""));}
 static void schedule(Context c){cancel(c);SharedPreferences p=c.getSharedPreferences("waqt",Context.MODE_PRIVATE);if(!p.getBoolean("reminders",true))return;JSONArray a=MainActivity.array(p.getString("calendar","[]"));MainActivity.Next n=MainActivity.next(a,ZonedDateTime.now(MainActivity.zone(a)));if(n!=null)((AlarmManager)c.getSystemService(Context.ALARM_SERVICE)).setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,n.at.toInstant().toEpochMilli(),pending(c,n.name));}
 public void onReceive(Context c,Intent i){String name=i.getStringExtra("prayer");if(name!=null&&!name.isEmpty()){NotificationManager m=(NotificationManager)c.getSystemService(Context.NOTIFICATION_SERVICE);m.createNotificationChannel(new NotificationChannel("waqt_prayers","Prayer reminders",NotificationManager.IMPORTANCE_HIGH));PendingIntent open=PendingIntent.getActivity(c,2,new Intent(c,MainActivity.class),PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);try{m.notify((int)(System.currentTimeMillis()&0xffff),new Notification.Builder(c,"waqt_prayers").setSmallIcon(android.R.drawable.ic_lock_idle_alarm).setContentTitle("Waqt | "+name).setContentText("Prayer time reminder").setContentIntent(open).setAutoCancel(true).build());}catch(SecurityException ignored){}}schedule(c);}
}
