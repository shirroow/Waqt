package com.shirroow.waqt;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.util.*;
import static java.lang.Math.*;

final class Times {
    static final double R=PI/180;
    static double sinD(double x){return sin(x*R);}
    static double cosD(double x){return cos(x*R);}
    static double angle(double latitude,double dec,double h){
        return acos((sinD(h)-sinD(latitude)*sinD(dec))/(cosD(latitude)*cosD(dec)))/R/15;
    }
    static long[] local(LocalDate d,double a,double b,ZoneId z){
        double j=d.toEpochDay()-10957.5+.5-b/360;
        double g=(357.529+.98560028*j)%360;
        double L=(280.459+.98564736*j+1.915*sinD(g)+.020*sinD(2*g))%360;
        double e=23.439-.00000036*j;
        double dec=asin(sinD(e)*sinD(L))/R;
        double ra=atan2(cosD(e)*sinD(L),cosD(L))/R;
        double eq=((280.459+.98564736*j-ra+360000180)%360-180)/15;
        double noon=12-b/15-eq;
        double sunset=angle(a,dec,-.833);
        double asr=angle(a,dec,atan(1/(1+tan(abs(a-dec)*R)))/R);
        double f=angle(a,dec,-18),i=angle(a,dec,-17);
        if(Double.isNaN(sunset)||Double.isNaN(asr))return null;
        double night=24-2*sunset;
        f=min(Double.isNaN(f)?12:f,sunset+night*18/60);
        i=min(Double.isNaN(i)?12:i,sunset+night*17/60);
        long[] times=new long[5];
        int n=0;
        for(double t:new double[]{-f,0,asr,sunset,i})times[n++]=d.toEpochDay()*86400000L+round(60*(noon+t))*60000L;
        while(Instant.ofEpochMilli(times[1]).atZone(z).toLocalDate().isBefore(d))for(int k=0;k<5;k++)times[k]+=86400000L;
        while(Instant.ofEpochMilli(times[1]).atZone(z).toLocalDate().isAfter(d))for(int k=0;k<5;k++)times[k]-=86400000L;
        return times;
    }
    static double qibla(double a,double b){
        double delta=(39.8262-b)*R;
        return (360+atan2(sin(delta),cosD(a)*tan(21.42249*R)-sinD(a)*cos(delta))/R)%360;
    }
}
