close all;
clear all;
clc;

data_U=load('C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\t001.d04.UU');
data_V=load('C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\t001.d04.VV');
data_W=load('C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\t001.d04.WW');
data_Z=load('C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\zz.txt');
data_hgt=load('C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\hgt.txt');
data_tke=load('C:\PAPER2_DATA\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_with_nudging_new_k_les\tke.txt');
 
data_time=data_U(:,1);
[m,n]=size(data_U);

x=data_Z-data_hgt;
u=data_U(:,2:n);
v=data_V(:,2:n);
w=data_W(:,2:n);

%Umag_time=sqrt(u.^2+v.^2+w.^2); 
Umag_time=sqrt(u.^2+v.^2); 
 
time_start=(7+24-8+15)*7500;
time_end=(7+24-8+16)*7500;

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
Umag_mean1=mean(Umag);

U=csvread('C:\PAPER2_DATA\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_with_nudging_new_k_les\sets\1790\radir_U_UMean.csv',1,0);
R=csvread('C:\PAPER2_DATA\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_with_nudging_new_k_les\sets\1790\radir_RMean_uuMean_uuRTotal.csv',1,0);
 
[m1,n1]=size(U);
[m2,n2]=size(R);
z_simu=U(:,1)-U(1,1);

u_mean=U(:,5);
v_mean=U(:,6);
w_mean=U(:,7);

Umag_mean=sqrt(u_mean.^2+v_mean.^2);

uu_mean=R(:,8);
 vv_mean=R(:,11);
ww_mean=R(:,13);
% 
R11_mean=R(:,2);
 R22_mean=R(:,5);
R33_mean=R(:,7);
% 
 uuR_mean=R(:,14);
vvR_mean=R(:,17);
 wwR_mean=R(:,19);


%k_resolved=0.5*(uu_mean+vv_mean+ww_mean);
%k_modeled=0.5*(R11_mean+R22_mean+R33_mean);
%k_total1=k_resolved+k_modeled;
TKE_mean2=0.5*(uuR_mean+vvR_mean+wwR_mean);
Iu=sqrt(uuR_mean./Umag_mean.^2);
Iv=sqrt(vvR_mean./Umag_mean.^2);
Iw=sqrt(wwR_mean./Umag_mean.^2);
I=sqrt(1/3*(Iu.^2+Iv.^2+Iw.^2));

%wind speed exp
u_exp_40=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','H2:H144');
ustd_exp_40=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','I2:I144');
vstd_exp_40=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','N2:N144');
z_exp_40=40;
u_exp_44=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','R2:R144');
ustd_exp_44=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','S2:S144');
vstd_exp_44=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','X2:X144');
z_exp_44=44;
u_exp_47=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AB2:AB144');
ustd_exp_47=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AC2:AC144');
vstd_exp_47=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AH2:AH144');
z_exp_47=47;
u_exp_58=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AL2:AL144');
ustd_exp_58=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AM2:AM144');
vstd_exp_58=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AR2:AR144');
z_exp_58=58;
u_exp_61=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AV2:AV144');
ustd_exp_61=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','AW2:AW144');
vstd_exp_61=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','BB2:BB144');
z_exp_61=61;
u_exp_73=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','BF2:BF144');
ustd_exp_73=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','BG2:BG144');
vstd_exp_73=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','BL2:BL144');
z_exp_73=73;
u_exp_91=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','BP2:BP144');
ustd_exp_91=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','BQ2:BQ144');
vstd_exp_91=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','BV2:BV144');
z_exp_91=91;
u_exp_101=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','BZ2:BZ144');
ustd_exp_101=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CA2:CA144');
vstd_exp_101=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CF2:CF144');
z_exp_101=101;
u_exp_113=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CJ2:CJ144');
ustd_exp_113=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CK2:CK144');
vstd_exp_113=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CP2:CP144');
z_exp_113=113;
u_exp_121=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CT2:CT144');
ustd_exp_121=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CU2:CU144');
vstd_exp_121=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','CZ2:CZ144');
z_exp_121=121;
u_exp_135=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','DD2:DD144');
ustd_exp_135=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','DE2:DE144');
vstd_exp_135=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','DJ2:DJ144');
z_exp_135=135;
u_exp_143=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','DN2:DN144');
ustd_exp_143=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','DO2:DO144');
vstd_exp_143=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','DT2:DT144');
z_exp_143=143;
HH=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','DZ2:DZ144');
MM=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','EA2:EA144');
SS=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx','山西榆社20221222','EB2:EB144');

data_time_exp=HH+MM/60+SS/3600;
%wind_speed_exp=[u_exp_40 u_exp_44 u_exp_47 u_exp_58 u_exp_61 u_exp_73 u_exp_91 u_exp_101 u_exp_113 u_exp_121 u_exp_135 u_exp_143];
%wind_direction_exp=[dir_exp_40 dir_exp_44 dir_exp_47 dir_exp_58 dir_exp_61 dir_exp_73 dir_exp_91 dir_exp_101 dir_exp_113 dir_exp_121 dir_exp_135 dir_exp_143];
%z_exp=[z_exp_40 z_exp_44 z_exp_47 z_exp_58 z_exp_61 z_exp_73 z_exp_91 z_exp_101 z_exp_113 z_exp_121 z_exp_135 z_exp_143];


%time_start_exp=13;%49391-13;
%time_end_exp=84670-13;%59975-13;
%time_exp=data_time_exp(time_start_exp:time_end_exp);
time_exp=data_time_exp;

wind_speed_exp=[u_exp_40 u_exp_44 u_exp_47 u_exp_58 u_exp_61 u_exp_73 u_exp_91 u_exp_101 u_exp_113 u_exp_121 u_exp_135 u_exp_143];
ustd_exp=[ustd_exp_40 ustd_exp_44 ustd_exp_47 ustd_exp_58 ustd_exp_61 ustd_exp_73 ustd_exp_91 ustd_exp_101 ustd_exp_113 ustd_exp_121 ustd_exp_135 ustd_exp_143];
vstd_exp=[vstd_exp_40 vstd_exp_44 vstd_exp_47 vstd_exp_58 vstd_exp_61 vstd_exp_73 vstd_exp_91 vstd_exp_101 vstd_exp_113 vstd_exp_121 vstd_exp_135 vstd_exp_143];
z_exp=[z_exp_40 z_exp_44 z_exp_47 z_exp_58 z_exp_61 z_exp_73 z_exp_91 z_exp_101 z_exp_113 z_exp_121 z_exp_135 z_exp_143];

time_start_exp=91-1;
time_end_exp=97-1;%59975-13;
Umag_exp=wind_speed_exp(time_start_exp:time_end_exp,:);
Umag_mean2_exp=mean(Umag_exp);

Ustd_exp=ustd_exp(time_start_exp:time_end_exp,:);
Ustd_mean2_exp=mean(Ustd_exp);
Vstd_exp=vstd_exp(time_start_exp:time_end_exp,:);
Vstd_mean2_exp=mean(Vstd_exp);
%Sigma_u=std(windspeed_u,1);
%Sigma_v=std(windspeed_v,1);
%Sigma_w=std(windspeed_w,1);

 %Sigma_exp=std(Umag_exp,1);
 Sigma_exp=Ustd_mean2_exp;
 Sigma_exp_v=Vstd_mean2_exp;
%Iu1=Sigma_u./Umag_mean2_exp;
%Iv1=Sigma_v./Umag_mean2_exp;
%Iw1=Sigma_w./Umag_mean2_exp;
I_exp= Sigma_exp./Umag_mean2_exp;
% u_exp_40_u=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','S13:S84670');
% u_exp_40_v=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','T13:T84670');
% u_exp_40_w=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','U13:U84670');
% u_exp_44_u=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','AA13:AA84670');
% u_exp_44_v=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','AB13:AB84670');
% u_exp_44_w=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','AC13:AC84670');
% u_exp_47_u=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','AI13:AI84670');
% u_exp_47_v=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','AJ13:AJ84670');
% u_exp_47_w=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','AK13:AK84670');
% u_exp_58_u=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','AQ13:AQ84670');
% u_exp_58_v=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','AR13:AR84670');
% u_exp_58_w=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','AS13:AS84670');
% u_exp_61_u=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','AY13:AY84670');
% u_exp_61_v=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','AZ13:AZ84670');
% u_exp_61_w=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','BA13:BA84670');
% u_exp_73_u=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','BG13:BG84670');
% u_exp_73_v=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','BH13:BH84670');
% u_exp_73_w=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','BI13:BI84670');
% u_exp_91_u=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','BO13:BO84670');
% u_exp_91_v=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','BP13:BP84670');
% u_exp_91_w=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','BQ13:BQ84670');
% u_exp_101_u=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','BW13:BW84670');
% u_exp_101_v=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','BX13:BX84670');
% u_exp_101_w=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','BY13:BY84670');
% u_exp_113_u=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','CE13:CE84670');
% u_exp_113_v=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','CF13:CF84670');
% u_exp_113_w=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','CG13:CG84670');
% u_exp_121_u=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','CM13:CM84670');
% u_exp_121_v=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','CN13:CN84670');
% u_exp_121_w=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','CO13:CO84670');
% u_exp_135_u=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','CU13:CU84670');
% u_exp_135_v=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','CV13:CV84670');
% u_exp_135_w=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','CW13:CW84670');
% u_exp_143_u=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','DC13:DC84670');
% u_exp_143_v=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','DD13:DD84670');
% u_exp_143_w=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\榆社雷达20221220.xlsx','榆社雷达20221220','DE13:DE84670');
% 
% wind_speed_exp_u=[u_exp_40_u u_exp_44_u u_exp_47_u u_exp_58_u u_exp_61_u u_exp_73_u u_exp_91_u u_exp_101_u u_exp_113_u u_exp_121_u u_exp_135_u u_exp_143_u];
% wind_speed_exp_v=[u_exp_40_v u_exp_44_v u_exp_47_v u_exp_58_v u_exp_61_v u_exp_73_v u_exp_91_v u_exp_101_v u_exp_113_v u_exp_121_v u_exp_135_v u_exp_143_v];
% wind_speed_exp_w=[u_exp_40_w u_exp_44_w u_exp_47_w u_exp_58_w u_exp_61_w u_exp_73_w u_exp_91_w u_exp_101_w u_exp_113_w u_exp_121_w u_exp_135_w u_exp_143_w];
% 
% Sigma_u_exp=std(wind_speed_exp_u(time_start_exp:time_end_exp,:),1);
% Sigma_v_exp=std(wind_speed_exp_v(time_start_exp:time_end_exp,:),1);
% Sigma_w_exp=std(wind_speed_exp_w(time_start_exp:time_end_exp,:),1);
% 
Sigma_u_exp=Sigma_exp;
Sigma_v_exp= Sigma_exp_v;
TKE_mean2_exp=0.5*(Sigma_u_exp.^2+Sigma_v_exp.^2);


yy1=interp1(z_simu,Umag_mean,z_exp,'spline');
yy1_error=yy1-Umag_mean2_exp;
yy1_relative_error=(yy1-Umag_mean2_exp)./Umag_mean2_exp;

yy2=interp1(x,Umag_mean1,z_exp,'spline');
yy2_error=yy2-Umag_mean2_exp;
yy2_relative_error=(yy2-Umag_mean2_exp)./Umag_mean2_exp;

Umag_mean_mod=Umag_mean2_exp+yy1-yy2;

yy3=interp1(z_simu,Umag_mean,z_exp,'spline');
yy3_error=yy3-Umag_mean_mod;
yy3_relative_error=(yy3-Umag_mean_mod)./Umag_mean_mod;

yy1=interp1(z_simu,Umag_mean,z_exp,'spline');
yy1_error=yy1-Umag_mean2_exp;
yy1_relative_error=(yy1-Umag_mean2_exp)./Umag_mean2_exp;

yy001=yy1;
uu001=Umag_mean2_exp;
Re_ws1 = calcE(yy001,uu001);

yy2=interp1(z_simu,I,z_exp,'spline');
yy2_error=yy2-I_exp;
yy2_relative_error=(yy2-I_exp)./I_exp;

yy002=yy2;
uu002=I_exp;
Re_ws2 = calcE(yy002,uu002);
%Umag_mean_mod=Umag_mean2_exp+yy1-yy2;

% yy3=interp1(z_simu,Umag_mean,z_exp,'spline');
% yy3_error=yy3-Umag_mean_mod;
% yy3_relative_error=(yy3-Umag_mean_mod)./Umag_mean_mod;

%h_ABL=850;
z_0=0.0624;
kar=0.4;
u_100=8.05;
uxin=u_100*kar/log((100+z_0)/z_0);
%uxin=0.34418812397;
I_100=0.070575749836846;
alpha=1/log10(100/z_0);
cmu=0.04343221;
z_obj=0:0.1:1500;
u_obj=uxin/kar*log((z_obj+z_0)/z_0);
%k_obj=uxin*uxin/sqrt(cmu)*(1-z_obj/h_ABL).^2.0;
I_obj=I_100*(z_obj/100).^(-alpha-0.05);

figure(1)
plot(Umag_mean2_exp,z_exp,'ok');
hold on
plot(u_obj,z_obj,'-b');
hold on
plot(Umag_mean1,x,'-g');
hold on
plot(Umag_mean,z_simu,'-r');
 %hold on 
%plot(Umag_mean_mod,z_exp,'og'); 

xlabel('wind speed');
ylabel('Height(m)');
title('wind speed in 榆社20221222 15:20-15:30');
%legend('radir','WRF','MMC DDES','MMC DDES modify');
legend('radir 1h avg','fit','WRF 1h avg','MMC DDES');
axis([0 30 0 1500]);

figure(5)
plot(TKE_mean2,z_simu,'-r');
hold on
plot(TKE_mean2_exp,z_exp,'ok');
 hold on
plot(data_tke,x,'-g');

xlabel('TKE');
ylabel('Height(m)');
title('TKE in 榆社20221222 15:20-15:30');
legend('MMC DDES','radir','WRF');
axis([0 10 0 200]);

figure(6)
plot(TKE_mean2,z_simu,'-r');
hold on
plot(TKE_mean2_exp,z_exp,'ok');
  hold on
plot(data_tke,x,'-g');

xlabel('TKE');
ylabel('Height(m)');
title('TKE in 榆社20221222 15:20-15:30');
legend('MMC DDES','radir','WRF');
axis([0 10 0 1500]);

figure(2)
plot(Umag_mean2_exp,z_exp,'ok');
hold on
plot(u_obj,z_obj,'-b');
hold on
plot(Umag_mean1,x,'-g');
hold on
plot(Umag_mean,z_simu,'-r');
 %hold on 
%plot(Umag_mean_mod,z_exp,'og'); 

xlabel('wind speed');
ylabel('Height(m)');
title('wind speed in 榆社20221222 15:20-15:30');
%legend('radir','WRF','MMC DDES','MMC DDES modify');
legend('radir 1h avg','fit','WRF 1h avg','MMC DDES');
axis([0 30 0 200]);

figure(3)
plot(I,z_simu,'-r');
hold on
plot(I_exp,z_exp,'ok');
hold on 
plot(I_obj,z_obj,'-b');

xlabel('TI');
ylabel('Height(m)');
title('TI nee in 榆社20221222 15:20-15:30');
legend('MMC DDES','radir 1h avg','fit');
axis([0 2 0 1500]);

figure(4)
plot(I,z_simu,'-r');
hold on
plot(I_exp,z_exp,'ok');
hold on 
plot(I_obj,z_obj,'-b');

xlabel('TI');
ylabel('Height(m)');
title('TI nee in 榆社20221222 15:20-15:30');
legend('MMC DDES','radir 1h avg','fit');
axis([0 2 0 200]);

yy2_error_mean_new=[mean(yy2_error) max(yy2_error) min(yy2_error)];
yy2_relative_error_new=[mean(yy2_relative_error) max(yy2_relative_error) min(yy2_relative_error)];

yy1_error_mean_new=[mean(yy1_error) max(yy1_error) min(yy1_error)];
yy1_relative_error_new=[mean(yy1_relative_error) max(yy1_relative_error) min(yy1_relative_error)];
