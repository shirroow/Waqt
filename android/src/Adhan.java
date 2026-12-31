package com.shirroow.waqt;
import android.app.*;
import android.content.*;
import android.os.*;
import android.media.*;
import org.json.*;
public class Adhan extends Service {
    MediaPlayer player;
    static Notification notification(Context c,int index,boolean sound){
        JSONObject cfg=Reminder.config(c);
        boolean ar=cfg.optBoolean("ar");
        String[] names=(ar?"الفجر الظهر العصر المغرب العشاء":"Fajr Dhuhr Asr Maghrib Isha").split(" ");
        NotificationManager nm=c.getSystemService(NotificationManager.class);
        NotificationChannel ch=new NotificationChannel(Reminder.CHANNEL,"Waqt",NotificationManager.IMPORTANCE_HIGH);
        ch.setSound(null,null);nm.createNotificationChannel(ch);
        Notification.Builder b=new Notification.Builder(c,Reminder.CHANNEL)
            .setSmallIcon(R.drawable.moon).setContentTitle((ar?"حان وقت صلاة ":"Time for ")+names[index])
            .setContentText(cfg.optString("city")).setCategory(Notification.CATEGORY_ALARM)
            .setContentIntent(PendingIntent.getActivity(c,2,new Intent(c,Main.class),Reminder.FLAGS))
            .setAutoCancel(!sound).setOngoing(sound).setShowWhen(true);
        if(sound){
            PendingIntent stop=PendingIntent.getService(c,3,new Intent(c,Adhan.class).setAction("stop"),Reminder.FLAGS);
            b.addAction(new Notification.Action.Builder(android.R.drawable.ic_media_pause,ar?"إيقاف الأذان":"Stop Adhan",stop).build());
            if(Build.VERSION.SDK_INT>=31)b.setForegroundServiceBehavior(Notification.FOREGROUND_SERVICE_IMMEDIATE);
        }
        return b.build();
    }
    static void banner(Context c,int index){
        c.getSystemService(NotificationManager.class).notify(490,notification(c,index,false));
    }
    public IBinder onBind(Intent i){return null;}
    AudioFocusRequest focus;
    public int onStartCommand(Intent i,int flags,int id){
        if(i==null||"stop".equals(i.getAction())){stopSelf();return START_NOT_STICKY;}
        int n=i.getIntExtra("index",0);
        startForeground(491,notification(this,n,true));
        try{
            if(player!=null)player.release();
            AudioAttributes attrs=new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build();
            focus=new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT).setAudioAttributes(attrs).setOnAudioFocusChangeListener(v->{if(v<0)stopSelf();}).build();
            if(getSystemService(AudioManager.class).requestAudioFocus(focus)!=AudioManager.AUDIOFOCUS_REQUEST_GRANTED){stopSelf();return START_NOT_STICKY;}
            player=MediaPlayer.create(this,R.raw.adhan,attrs,0);
            player.setOnCompletionListener(p->stopSelf());
            player.setOnErrorListener((p,x,y)->{stopSelf();return true;});
            player.start();
        }catch(Exception e){stopSelf();banner(this,n);}
        return START_NOT_STICKY;
    }
    public void onDestroy(){
        if(player!=null)player.release();
        if(focus!=null)getSystemService(AudioManager.class).abandonAudioFocusRequest(focus);
        stopForeground(true);super.onDestroy();
    }
}
