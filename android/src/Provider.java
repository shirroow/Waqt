package com.shirroow.waqt;
import java.time.*;
import java.time.format.*;
import java.net.*;
import java.io.*;
import org.json.*;
import java.util.Locale;
class Provider {
    static JSONObject fetch(JSONObject cfg,LocalDate date,ZoneId zone)throws Exception{
        String pos="lat="+cfg.getString("lat")+"&lng="+cfg.getString("lon");
        String coords="latitude="+cfg.getString("lat")+"&longitude="+cfg.getString("lon");
        String z=URLEncoder.encode(zone.getId(),"UTF-8");
        String dm=date.format(DateTimeFormatter.ofPattern("dd-MM-yyyy",Locale.ROOT));
        String[] urls={
            "api.aladhan.com/v1/timings/"+dm+"?"+coords+"&method=3&iso8601=true&timezonestring="+z,
            "islamcave.com/api/prayer-times?"+coords+"&method=MWL&attribution=islamcave.com&timezone="+z+"&date="+date,
            "api.sitp.app/api/v1/prayer-times/?"+coords+"&method=mwl&date_str="+date+"&timezone_str="+z+"&apply_zone_rules=false",
            "praycalc.com/api/prayers?"+pos+"&tz="+z+"&method=MWL&from="+date+"&to="+date,
            "niyyara.com/api/prayer/times?"+pos+"&method=MWL&madhab=shafi&tz="+z+"&date="+date,
            "ummahapi.com/api/prayer-times?"+pos+"&method=MWL&date="+date,
            "qurangallery.com/prayer/api/timetable?"+pos+"&method=mwl&asr=standard&days=1&from="+date,
            "api.glianalabs.com/v1/tools/prayer-times?"+pos+"&method=mwl&date="+date,
            "zikrequran.com/api/prayer-times?"+pos+"&method=3&month="+date.getMonthValue()+"&year="+date.getYear(),
            "azan.quran.et/v1/prayer-times?"+pos+"&method=MuslimWorldLeague&date="+date+"&timezone="+z};
        for(int i=0;i<urls.length;i++){
            if(Thread.interrupted())throw new InterruptedException();
            HttpURLConnection c=null;
            try{
                c=(HttpURLConnection)new URL("https://"+urls[i]).openConnection();c.setConnectTimeout(4500);c.setReadTimeout(6000);
                c.setRequestProperty("User-Agent","Waqt/2.2 Android");c.setRequestProperty("Accept","application/json");
                StringBuilder buf=new StringBuilder();
                try(Reader in=new InputStreamReader(c.getInputStream(),"UTF-8")){
                    char[] block=new char[4096];int n;
                    while((n=in.read(block))!=-1){buf.append(block,0,n);if(buf.length()>500000)throw new IOException();}
                }
                JSONObject obj=i==3?new JSONArray(buf.toString()).getJSONObject(0):new JSONObject(buf.toString());
                JSONObject times;
                ZoneId tz=zone;
                switch(i){
                    case 0:times=obj.getJSONObject("data").getJSONObject("timings");break;
                    case 1:times=obj.getJSONObject("data").getJSONObject("times");break;
                    case 2:times=obj;break;
                    case 3:times=obj.getJSONObject("prayers");break;
                    case 4:times=obj.getJSONObject("times");break;
                    case 5:obj=obj.getJSONObject("data");times=obj.getJSONObject("prayer_datetimes");break;
                    case 6:obj=obj.getJSONArray("days").getJSONObject(0);times=obj;break;
                    case 7:times=obj.getJSONObject("times");tz=ZoneOffset.ofTotalSeconds((int)(obj.getJSONObject("location").getDouble("utc_offset")*3600));break;
                    case 8:obj=obj.getJSONObject("data").getJSONArray("days").getJSONObject(date.getDayOfMonth()-1);if(!dm.equals(obj.getString("gregorian")))continue;times=obj.getJSONObject("timings");break;
                    default:times=obj.getJSONObject("data").getJSONObject("times");
                }
                if(i>=2&&i<=7&&!date.toString().equals(obj.getString("date")))continue;
                long[] ref=Times.local(date,cfg.getDouble("lat"),cfg.getDouble("lon"),zone);
                long[] t=new long[5];String[] fields={"Fajr","Dhuhr","Asr","Maghrib","Isha"};
                for(int j=0;j<5;j++){
                    String f=times.has(fields[j])?fields[j]:fields[j].toLowerCase(Locale.ROOT);
                    String val=i==9?times.getJSONObject(f).getString("utc"):times.getString(f);
                    t[j]=val.contains("T")?OffsetDateTime.parse(val).toInstant().toEpochMilli():date.atTime(LocalTime.parse(val)).atZone(tz).toInstant().toEpochMilli();
                    if(j==4&&t[j]<t[j-1])t[j]+=86400000L;
                    if(j>0&&t[j]<=t[j-1]||ref!=null&&Math.abs(t[j]-ref[j])>2700000L)throw new IOException();
                }
                if(!Instant.ofEpochMilli(t[1]).atZone(zone).toLocalDate().equals(date))continue;
                return new JSONObject().put("location",Reminder.key(cfg)).put("times",new JSONArray(t)).put("provider",c.getURL().getHost());
            }catch(Exception ignored){}finally{if(c!=null)c.disconnect();}
        }
        throw new IOException();
    }
}
