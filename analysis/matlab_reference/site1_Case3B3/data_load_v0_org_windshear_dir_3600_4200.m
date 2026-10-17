clear all;
clc;

data_U=load('C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\t001.d04.UU');
data_V=load('C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\t001.d04.VV');
data_W=load('C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\t001.d04.WW');
data_Z=load('C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\zz.txt');
data_hgt=load('C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\hgt.txt');
data_time=data_U(:,1);
[m,n]=size(data_U);

x=data_Z-data_hgt;
u=data_U(:,2:n);
v=data_V(:,2:n);
w=data_W(:,2:n);

%Umag_time=sqrt(u.^2+v.^2+w.^2); 
Umag_time=sqrt(u.^2+v.^2); 
 
time_start=(7+24+15-8)*7500;
time_end=(7+24+16-8)*7500;

windspeed_u=u(time_start:time_end,:);
windspeed_v=v(time_start:time_end,:);
windspeed_w=w(time_start:time_end,:);

%Umag=sqrt(windspeed_u.^2+windspeed_v.^2+windspeed_w.^2); 
Umag=sqrt(windspeed_u.^2+windspeed_v.^2); 

windspeed_u_mean=mean(windspeed_u);
windspeed_v_mean=mean(windspeed_v);
windspeed_w_mean=mean(windspeed_w);
%Umag_mean=sqrt(windspeed_u_mean.^2+windspeed_v_mean.^2+windspeed_w_mean.^2); 
%Umag_mean=sqrt(windspeed_u_mean.^2+windspeed_v_mean.^2); 
Umag_mean2=mean(Umag);

Dir_yy=mod(270-atan2(windspeed_v_mean,windspeed_u_mean)/pi*180,360); 


U=csvread('C:\PAPER2_DATA\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_with_nudging_new_k_les_mod_test3_newtest9_mod3\sets\4181\radir_U_UMean.csv',1,0);
R=csvread('C:\PAPER2_DATA\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_with_nudging_new_k_les_mod_test3_newtest9_mod3\sets\4181\radir_RMean_uuMean_uuRTotal.csv',1,0);
 
[m1,n1]=size(U);
[m2,n2]=size(R);
z_simu=U(:,1)-U(1,1);

u_mean=U(:,5);
v_mean=U(:,6);
w_mean=U(:,7);

Umag_mean=sqrt(u_mean.^2+v_mean.^2);

Dir_yy_mmc=mod(270-atan2(v_mean,u_mean)/pi*180,360); 

%wind speed exp
u_exp_40=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','H2:H144');
ustd_exp_40=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','I2:I144');
z_exp_40=40;
u_exp_44=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','R2:R144');
ustd_exp_44=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','S2:S144');
z_exp_44=44;
u_exp_47=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AB2:AB144');
ustd_exp_47=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AC2:AC144');
z_exp_47=47;
u_exp_58=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AL2:AL144');
ustd_exp_58=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AM2:AM144');
z_exp_58=58;
u_exp_61=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AV2:AV144');
ustd_exp_61=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AW2:AW144');
z_exp_61=61;
u_exp_73=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','BF2:BF144');
ustd_exp_73=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','BG2:BG144');
z_exp_73=73;
u_exp_91=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','BP2:BP144');
ustd_exp_91=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','BQ2:BQ144');
z_exp_91=91;
u_exp_101=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','BZ2:BZ144');
ustd_exp_101=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CA2:CA144');
z_exp_101=101;
u_exp_113=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CJ2:CJ144');
ustd_exp_113=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CK2:CK144');
z_exp_113=113;
u_exp_121=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CT2:CT144');
ustd_exp_121=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CU2:CU144');
z_exp_121=121;
u_exp_135=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','DD2:DD144');
ustd_exp_135=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','DE2:DE144');
z_exp_135=135;
u_exp_143=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','DN2:DN144');
ustd_exp_143=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','DO2:DO144');
z_exp_143=143;
HH=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','DZ2:DZ144');
MM=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','EA2:EA144');
SS=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','EB2:EB144');

dir_exp_40=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','L2:L144');
dir_exp_44=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','V2:V144');
dir_exp_47=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AF2:AF144');
dir_exp_58=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AP2:AP144');
dir_exp_61=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AZ2:AZ144');
dir_exp_73=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','BJ2:BJ144');
dir_exp_91=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','BT2:BT144');
dir_exp_101=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CD2:CD144');
dir_exp_113=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CN2:CN144');
dir_exp_121=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CX2:CX144');
dir_exp_135=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','DH2:DH144');
dir_exp_143=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','DR2:DR144');

data_time_exp=HH+MM/60+SS/3600;


wind_speed_exp=[u_exp_40 u_exp_44 u_exp_47 u_exp_58 u_exp_61 u_exp_73 u_exp_91 u_exp_101 u_exp_113 u_exp_121 u_exp_135 u_exp_143];
wind_speed_std=[ustd_exp_40 ustd_exp_44 ustd_exp_47 ustd_exp_58 ustd_exp_61 ustd_exp_73 ustd_exp_91 ustd_exp_101 ustd_exp_113 ustd_exp_121 ustd_exp_135 ustd_exp_143];
wind_direction_exp=[dir_exp_40 dir_exp_44 dir_exp_47 dir_exp_58 dir_exp_61 dir_exp_73 dir_exp_91 dir_exp_101 dir_exp_113 dir_exp_121 dir_exp_135 dir_exp_143];
z_exp=[z_exp_40 z_exp_44 z_exp_47 z_exp_58 z_exp_61 z_exp_73 z_exp_91 z_exp_101 z_exp_113 z_exp_121 z_exp_135 z_exp_143];

time_start_exp=91-1;% 22-1;%49391-13; %56447-13;%52919-13;%49391-13;
time_end_exp= 97-1;%28-1; %52919-13;%59975-13;
%windspeed_u_exp=u(time_start_exp:time_end_exp,:);
%windspeed_v_exp=v(time_start_exp:time_end_exp,:);
%windspeed_w_exp=w(time_start_exp:time_end_exp,:);

%Umag=sqrt(windspeed_u.^2+windspeed_v.^2+windspeed_w.^2); 
%Umag_exp=sqrt(windspeed_u_exp.^2+windspeed_v_exp.^2); 

%windspeed_u_mean_exp=mean(windspeed_u_exp);
%windspeed_v_mean_exp=mean(windspeed_v_exp);
%windspeed_w_mean_exp=mean(windspeed_w_exp);
%Umag_mean=sqrt(windspeed_u_mean.^2+windspeed_v_mean.^2+windspeed_w_mean.^2); 
%Umag_mean=sqrt(windspeed_u_mean.^2+windspeed_v_mean.^2); 
Umag_exp=wind_speed_exp(time_start_exp:time_end_exp,:);
DIR_exp=wind_direction_exp(time_start_exp:time_end_exp,:);
DIR_exp_mean=mean(DIR_exp);
Umag_mean2_exp=mean(Umag_exp);
DIR_exp_180_move=DIR_exp-(sign(DIR_exp-180))*180;
DIR_exp_mean_180_move=mean(DIR_exp_180_move);
Umag_std=wind_speed_std(time_start_exp:time_end_exp,:);
Umag_std_mean=mean(Umag_std);

figure(1)
%plot(u_obj,z_obj,'-b');
%hold on
plot(x,Umag_mean2,'-r');
%plot(umag_mean,z_simu,'-r');
%hold on
%plot(umag_mean_b,z_simu,'-g');
hold on
errorbar(z_exp,Umag_mean2_exp,Umag_std_mean,'ok');
 hold on
plot(z_simu,Umag_mean,'-g');

xlabel('wind speed');
ylabel('Height(m)');
title('wind speed in 榆社 20221216 15:20-15:30');
legend('WRF','radir','mmc');
axis([0 200 0 30]);

figure(2)
%plot(u_obj,z_obj,'-b');
%hold on
plot(Dir_yy-(sign(Dir_yy-180))*180,x,'-r');
%plot(umag_mean,z_simu,'-r');
%hold on
%plot(umag_mean_b,z_simu,'-g');
hold on
plot(Dir_yy_mmc-(sign(Dir_yy_mmc-180))*180,z_simu,'-g');
%plot(umag_mean,z_simu,'-r');
%hold on
%plot(umag_mean_b,z_simu,'-g');
hold on
plot(DIR_exp_mean_180_move,z_exp,'ok');
 

xlabel('wind direction');
ylabel('Height(m)');
title('wind direction in 榆社 20221216 15:20-15:30');
legend('WRF','MMC','radir');
axis([0 360 0 200]);

figure(3)
%plot(u_obj,z_obj,'-b');
%hold on
plot(Dir_yy-(sign(Dir_yy-180))*180,x,'-r');
%plot(umag_mean,z_simu,'-r');
%hold on
%plot(umag_mean_b,z_simu,'-g');
hold on
plot(Dir_yy_mmc-(sign(Dir_yy_mmc-180))*180,z_simu,'-g');
%plot(umag_mean,z_simu,'-r');
%hold on
%plot(umag_mean_b,z_simu,'-g');
hold on
plot(DIR_exp_mean_180_move,z_exp,'ok');
 

xlabel('wind direction');
ylabel('Height(m)');
title('wind direction in 榆社 20221216 15:20-15:30');
legend('WRF','MMC','radir');
axis([0 360 0 1500]);

yy1=interp1(x,Umag_mean2,z_exp,'spline');
yy1_error=yy1-Umag_mean2_exp;
yy1_relative_error=(yy1-Umag_mean2_exp)./Umag_mean2_exp;
yy1_error_mean=mean(yy1_error);
yy1_relative_error_mean=mean(yy1_relative_error);


yy001=yy1;
uu001=Umag_mean2_exp;
Re_ws1 = calcE(yy001,uu001);


yy2=interp1(x,Dir_yy-(sign(Dir_yy-180))*180,z_exp,'spline');
yy2_error=yy2-DIR_exp_mean_180_move;
yy2_relative_error=(yy2-DIR_exp_mean_180_move)./DIR_exp_mean_180_move;

yy002=yy2;
uu002=DIR_exp_mean_180_move;
Re_ws2 = calcE(yy002,uu002);
 
yy2_error_mean=mean(yy2_error);
yy2_relative_error_mean=mean(yy2_relative_error);


yy2_error_mean_new=[mean(yy2_error) max(yy2_error) min(yy2_error)];
yy2_relative_error_new=[mean(yy2_relative_error) max(yy2_relative_error) min(yy2_relative_error)];

yy1_error_mean_new=[mean(yy1_error) max(yy1_error) min(yy1_error)];
yy1_relative_error_new=[mean(yy1_relative_error) max(yy1_relative_error) min(yy1_relative_error)];

