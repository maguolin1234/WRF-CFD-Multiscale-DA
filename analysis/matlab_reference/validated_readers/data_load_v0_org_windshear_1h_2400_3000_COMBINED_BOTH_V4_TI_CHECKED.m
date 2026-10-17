close all;
clear all;
clc;

% ===================== USER SETTING =====================
% Temporary wind-speed correction factor for MOD.
% Keep 1.2804 for now; change ONLY this value later when the factor is updated.
speed_scale = 1.2804;
% ========================================================

% ===================== calculate BOTH org and mod =====================
% org : original calculation (no correction)
% mod : modified calculation (Umag_mean_raw / speed_scale)
% Both are calculated, compared with EXP, exported, and plotted together.
% ======================================================================

data_U=load('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\t0001.d04.UU');
data_V=load('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\t0001.d04.VV');
data_W=load('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\t0001.d04.WW');
data_Z=load('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\zz.txt');
data_hgt=load('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\hgt.txt');
data_tke=load('C:\PAPER2_DATA\tian\shujuchuli\GW\turbulentinlet\inflow\mile_2023_09_17_23_LES_k__new_method\tke.txt');

data_time=data_U(:,1);
[m,n]=size(data_U);

data_tke=data_tke(1:n-1);

x=data_Z-data_hgt;
u=data_U(:,2:n);
v=data_V(:,2:n);
w=data_W(:,2:n);

%Umag_time=sqrt(u.^2+v.^2+w.^2); 
Umag_time=sqrt(u.^2+v.^2); 
 
 time_start=(47-8)*1620*2;
 time_end=(48-8)*1620*2;
% time_start=(47.517-8)*1620*2;
% time_end=(47.683-8)*1620*2;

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

Dir_yy=mod(270-atan2(windspeed_v_mean,windspeed_u_mean)/pi*180,360); 

U=csvread('C:\PAPER2_DATA\tian\shujuchuli\GW\turbulentinlet\mile_2023_09_17_23_LES_k_pre_lemos_test_openTerrain_suc_test_test1\sets\2990\radir_U_UMean.csv',1,0);
R=csvread('C:\PAPER2_DATA\tian\shujuchuli\GW\turbulentinlet\mile_2023_09_17_23_LES_k_pre_lemos_test_openTerrain_suc_test_test1\sets\2990\radir_RMean_uuMean_uuRTotal.csv',1,0);
 
[m1,n1]=size(U);
[m2,n2]=size(R);
z_simu=U(:,1)-U(1,1);

u_mean=U(:,5);
v_mean=U(:,6);
w_mean=U(:,7);

Umag_mean_raw=sqrt(u_mean.^2+v_mean.^2);
Umag_mean_org=Umag_mean_raw;
Umag_mean_mod=Umag_mean_raw/speed_scale;
disp('[MODE] calculating BOTH org and mod');
disp(['[INFO] speed_scale = ' num2str(speed_scale)]);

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

Dir_yy_mmc=mod(270-atan2(v_mean,u_mean)/pi*180,360)-96; 

%k_resolved=0.5*(uu_mean+vv_mean+ww_mean);
%k_modeled=0.5*(R11_mean+R22_mean+R33_mean);
%k_total1=k_resolved+k_modeled;
%TKE_mean2=0.5*(uuR_mean+vvR_mean+wwR_mean);
% TI calculated for BOTH definitions of MMC wind speed
Iu_org=sqrt(uuR_mean./Umag_mean_org.^2);
Iv_org=sqrt(vvR_mean./Umag_mean_org.^2);
Iw_org=sqrt(wwR_mean./Umag_mean_org.^2);
I_org=sqrt(1/3*(Iu_org.^2+Iv_org.^2+Iw_org.^2));

Iu_mod=sqrt(uuR_mean./Umag_mean_mod.^2);
Iv_mod=sqrt(vvR_mean./Umag_mean_mod.^2);
Iw_mod=sqrt(wwR_mean./Umag_mean_mod.^2);
I_mod=sqrt(1/3*(Iu_mod.^2+Iv_mod.^2+Iw_mod.^2));

% Since TKE/Reynolds stresses are unchanged while U_mod = U_org/speed_scale,
% TI_mod should equal speed_scale * TI_org (apart from round-off).
TI_scale_check = max(abs(I_mod - speed_scale.*I_org));
disp(['[CHECK] max|I_mod - speed_scale*I_org| = ' num2str(TI_scale_check)]);
valid_ti_scale = isfinite(I_org) & isfinite(I_mod) & (abs(I_org) > eps);
if any(valid_ti_scale)
    TI_ratio_check = mean(I_mod(valid_ti_scale)./I_org(valid_ti_scale));
    disp(['[CHECK] mean(I_mod/I_org) = ' num2str(TI_ratio_check) ...
          ' ; expected = ' num2str(speed_scale)]);
end

TKE_mean2=0.5*(uuR_mean+vvR_mean+wwR_mean);

%wind speed exp
u_exp_40=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','Q13:Q86411');
dir_exp_40=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','R13:R86411');
z_exp_40=40;
u_exp_60=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','Y13:Y86411');
dir_exp_60=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','Z13:Z86411');
z_exp_60=60;
u_exp_80=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AG13:AG86411');
dir_exp_80=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AH13:AH86411');
z_exp_80=80;
u_exp_90=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AO13:AO86411');
dir_exp_90=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AP13:AP86411');
z_exp_90=90;
u_exp_100=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AW13:AW86411');
dir_exp_100=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AX13:AX86411');
z_exp_100=100;
u_exp_110=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BE13:BE86411');
dir_exp_110=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BF13:BF86411');
z_exp_110=110;
u_exp_120=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BM13:BM86411');
dir_exp_120=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BN13:BN86411');
z_exp_120=120;
u_exp_140=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BU13:BU86411');
dir_exp_140=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BV13:BV86411');
z_exp_140=140;
u_exp_160=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','CC13:CC86411');
dir_exp_160=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','CD13:CD86411');
z_exp_160=160;
u_exp_180=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','CK13:CK86411');
dir_exp_180=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','CL13:CL86411');
z_exp_180=180;
u_exp_200=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','CS13:CS86411');
dir_exp_200=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','CT13:CT86411');
z_exp_200=200;
u_exp_210=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','DA13:DA86411');
dir_exp_210=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','DB13:DB86411');
z_exp_210=210;


u_x_40=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','S13:S86411');
u_y_40=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','T13:T86411');
u_z_40=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','U13:U86411');

u_x_60=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AA13:AA86411');
u_y_60=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AB13:AB86411');
u_z_60=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AC13:AC86411');

u_x_80=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AI13:AI86411');
u_y_80=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AJ13:AJ86411');
u_z_80=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AK13:AK86411');

u_x_90=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AQ13:AQ86411');
u_y_90=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AR13:AR86411');
u_z_90=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AS13:AS86411');

u_x_100=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AY13:AY86411');
u_y_100=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','AZ13:AZ86411');
u_z_100=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BA13:BA86411');

u_x_110=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BG13:BG86411');
u_y_110=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BH13:BH86411');
u_z_110=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BI13:BI86411');

u_x_120=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BO13:BO86411');
u_y_120=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BP13:BP86411');
u_z_120=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BQ13:BQ86411');

u_x_140=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BW13:BW86411');
u_y_140=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BX13:BX86411');
u_z_140=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','BY13:BY86411');

u_x_160=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','CE13:CE86411');
u_y_160=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','CF13:CF86411');
u_z_160=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','CG13:CG86411');

u_x_180=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','CM13:CM86411');
u_y_180=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','CN13:CN86411');
u_z_180=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','CO13:CO86411');

u_x_200=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','CU13:CU86411');
u_y_200=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','CV13:CV86411');
u_z_200=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','CW13:CW86411');

u_x_210=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','DC13:DC86411');
u_y_210=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','DD13:DD86411');
u_z_210=xlsread('C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx','弥勒20230917','DE13:DE86411');

wind_speed_exp=[u_exp_40 u_exp_60 u_exp_80 u_exp_90 u_exp_100 u_exp_110 u_exp_120 u_exp_140 u_exp_160 u_exp_180 u_exp_200 u_exp_210];
wind_direction_exp=[dir_exp_40 dir_exp_60 dir_exp_80 dir_exp_90 dir_exp_100 dir_exp_110 dir_exp_120 dir_exp_140 dir_exp_160 dir_exp_180 dir_exp_200 dir_exp_210];
z_exp=[z_exp_40 z_exp_60 z_exp_80 z_exp_90 z_exp_100 z_exp_110 z_exp_120 z_exp_140 z_exp_160 z_exp_180 z_exp_200 z_exp_210];

windspeed_u_exp=[u_x_40 u_x_60 u_x_80 u_x_90 u_x_100 u_x_110 u_x_120 u_x_140 u_x_160 u_x_180 u_x_200 u_x_210];
windspeed_v_exp=[u_y_40 u_y_60 u_y_80 u_y_90 u_y_100 u_y_110 u_y_120 u_y_140 u_y_160 u_y_180 u_y_200 u_y_210];
windspeed_w_exp=[u_z_40 u_z_60 u_z_80 u_z_90 u_z_100 u_z_110 u_z_120 u_z_140 u_z_160 u_z_180 u_z_200 u_z_210];

% time_start_exp=84672-13;%49391-13;
% time_end_exp=85271-13;%59975-13;
time_start_exp= 82812-13; %50412-13;
time_end_exp= 86411-13;%54012-13; 
Umag_exp=wind_speed_exp(time_start_exp:time_end_exp,:);
Umag_mean2_exp=mean(Umag_exp);
wind_direction_exp_mean=mean(wind_direction_exp);
Sigma_u_exp=std(windspeed_u_exp(time_start_exp:time_end_exp,:),1);
 Sigma_v_exp=std(windspeed_v_exp(time_start_exp:time_end_exp,:),1);
 Sigma_w_exp=std(windspeed_w_exp(time_start_exp:time_end_exp,:),1);
 Sigma_exp=std(Umag_exp,1);
Iu1=Sigma_u_exp./Umag_mean2_exp;
Iv1=Sigma_v_exp./Umag_mean2_exp;
Iw1=Sigma_w_exp./Umag_mean2_exp;

% Two OBS TI definitions are kept explicitly:
% 1) scalar-speed TI: std(|U_h|)/mean(|U_h|)
% 2) 3-component equivalent TI: sqrt((Iu^2+Iv^2+Iw^2)/3)
% MMC I_org/I_mod use the 3-component equivalent definition, so the
% PRIMARY apples-to-apples comparison must use I_exp_3c.
I_exp_speed = Sigma_exp./Umag_mean2_exp;
I_exp_3c = sqrt(1/3*(Iu1.^2+Iv1.^2+Iw1.^2));
I_exp = I_exp_3c;   % primary OBS TI used for ratios/metrics below

DIR_exp=wind_direction_exp(time_start_exp:time_end_exp,:);
DIR_exp_mean=mean(DIR_exp);

% Keep both OBS TKE definitions. CFD TKE_mean2 contains uu+vv+ww, therefore
% the consistent PRIMARY OBS TKE is the 3-component definition.
TKE_exp_2c = 0.5*(Sigma_u_exp.^2+Sigma_v_exp.^2);
TKE_exp_3c = 0.5*(Sigma_u_exp.^2+Sigma_v_exp.^2+Sigma_w_exp.^2);
TKE_mean2_exp = TKE_exp_3c;
% ===================== MMC vs EXP ratio (BOTH org + mod, including TI) =====================
Umag_mmc_org_atExp = interp1(z_simu, Umag_mean_org, z_exp, 'spline');
Umag_mmc_mod_atExp = interp1(z_simu, Umag_mean_mod, z_exp, 'spline');
I_mmc_org_atExp     = interp1(z_simu, I_org,         z_exp, 'spline');
I_mmc_mod_atExp     = interp1(z_simu, I_mod,         z_exp, 'spline');
TKE_mmc_atExp       = interp1(z_simu, TKE_mean2,     z_exp, 'spline');

ratio_U_org = Umag_mmc_org_atExp ./ Umag_mean2_exp;
ratio_U_mod = Umag_mmc_mod_atExp ./ Umag_mean2_exp;
ratio_TI_org = I_mmc_org_atExp ./ I_exp;
ratio_TI_mod = I_mmc_mod_atExp ./ I_exp;
ratio_TKE    = TKE_mmc_atExp   ./ TKE_mean2_exp;

goodU_org  = isfinite(ratio_U_org);
goodU_mod  = isfinite(ratio_U_mod);
goodTI_org = isfinite(ratio_TI_org);
goodTI_mod = isfinite(ratio_TI_mod);
goodTKE    = isfinite(ratio_TKE);

U_exp_avg_org  = mean(Umag_mean2_exp(goodU_org));
U_org_avg      = mean(Umag_mmc_org_atExp(goodU_org));
ratioU_org_avg = mean(ratio_U_org(goodU_org));

U_exp_avg_mod  = mean(Umag_mean2_exp(goodU_mod));
U_mod_avg      = mean(Umag_mmc_mod_atExp(goodU_mod));
ratioU_mod_avg = mean(ratio_U_mod(goodU_mod));

TI_exp_avg_org  = mean(I_exp(goodTI_org));
TI_org_avg      = mean(I_mmc_org_atExp(goodTI_org));
ratioTI_org_avg = mean(ratio_TI_org(goodTI_org));

TI_exp_avg_mod  = mean(I_exp(goodTI_mod));
TI_mod_avg      = mean(I_mmc_mod_atExp(goodTI_mod));
ratioTI_mod_avg = mean(ratio_TI_mod(goodTI_mod));

TKE_exp_avg  = mean(TKE_mean2_exp(goodTKE));
TKE_mmc_avg  = mean(TKE_mmc_atExp(goodTKE));
ratioTKE_avg = mean(ratio_TKE(goodTKE));

% Columns: EXP U, org U, org ratio, mod U, mod ratio,
%          OBS TI (3c primary), OBS TI (scalar-speed reference),
%          org TI, org TI ratio, mod TI, mod TI ratio,
%          OBS TKE (3c primary), OBS TKE (2c reference), MMC TKE, TKE ratio
outMat = [ ...
    Umag_mean2_exp(:), Umag_mmc_org_atExp(:), ratio_U_org(:), ...
    Umag_mmc_mod_atExp(:), ratio_U_mod(:), ...
    I_exp_3c(:), I_exp_speed(:), ...
    I_mmc_org_atExp(:), ratio_TI_org(:), ...
    I_mmc_mod_atExp(:), ratio_TI_mod(:), ...
    TKE_exp_3c(:), TKE_exp_2c(:), TKE_mmc_atExp(:), ratio_TKE(:) ...
    ];

% Last row = averages. For reference-only columns use their direct mean.
outMat = [outMat; ...
    U_exp_avg_org, U_org_avg, ratioU_org_avg, ...
    U_mod_avg, ratioU_mod_avg, ...
    TI_exp_avg_org, mean(I_exp_speed(isfinite(I_exp_speed))), ...
    TI_org_avg, ratioTI_org_avg, ...
    TI_mod_avg, ratioTI_mod_avg, ...
    TKE_exp_avg, mean(TKE_exp_2c(isfinite(TKE_exp_2c))), TKE_mmc_avg, ratioTKE_avg];

outCsv = fullfile(pwd, 'MMC_vs_EXP_ratio_byHeight.csv');
fid = fopen(outCsv, 'w');
fprintf(fid, ['U_EXP,U_MMC_org,Ratio_U_org(sim/exp),U_MMC_mod,Ratio_U_mod(sim/exp),' ...
    'TI_EXP_3c_primary,TI_EXP_speed_reference,TI_MMC_org,Ratio_TI_org(sim/exp),' ...
    'TI_MMC_mod,Ratio_TI_mod(sim/exp),TKE_EXP_3c_primary,TKE_EXP_2c_reference,' ...
    'TKE_MMC,Ratio_TKE(sim/exp)\n']);
fclose(fid);
dlmwrite(outCsv, outMat, '-append', 'delimiter', ',', 'precision', '%.8f');
disp(['[OK] MMC_vs_EXP_ratio_byHeight.csv saved (U + TI: ORG/MOD; TKE unchanged): ' outCsv]);
% ================================================================================

% ===================== profile errors and metrics: BOTH org + mod =====================
yy1_org=interp1(z_simu,Umag_mean_org,z_exp,'spline');
yy1_mod=interp1(z_simu,Umag_mean_mod,z_exp,'spline');
yy1_org_error=yy1_org-Umag_mean2_exp;
yy1_mod_error=yy1_mod-Umag_mean2_exp;
yy1_org_relative_error=yy1_org_error./Umag_mean2_exp;
yy1_mod_relative_error=yy1_mod_error./Umag_mean2_exp;

yy2_org=interp1(z_simu,I_org,z_exp,'spline');
yy2_mod=interp1(z_simu,I_mod,z_exp,'spline');
yy2_org_error=yy2_org-I_exp;
yy2_mod_error=yy2_mod-I_exp;
yy2_org_relative_error=yy2_org_error./I_exp;
yy2_mod_relative_error=yy2_mod_error./I_exp;

% calcE merged here. Four comparisons are evaluated in one pass:
pairCalc = {yy1_org, yy1_mod, yy2_org, yy2_mod};
pairReal = {Umag_mean2_exp, Umag_mean2_exp, I_exp, I_exp};
pairName = {'wind speed ORG', 'wind speed MOD', 'TI ORG', 'TI MOD'};
Re_all = cell(1,4);

for kk = 1:4
    dataCalc_i = pairCalc{kk}(:);
    dataReal_i = pairReal{kk}(:);

    if length(dataCalc_i) ~= length(dataReal_i)
        error('Metric input lengths do not match for %s.', pairName{kk});
    end

    len_i = length(dataReal_i);
    err_i = dataCalc_i - dataReal_i;

    Re_i.SSE  = sum(err_i.^2);
    Re_i.MSE  = Re_i.SSE / len_i;
    Re_i.RMSE = sqrt(Re_i.MSE);
    Re_i.MAE  = sum(abs(err_i)) / len_i;

    SST_i = sum((dataReal_i - mean(dataReal_i)).^2);
    if SST_i > 0
        Re_i.R2 = 1 - Re_i.SSE / SST_i;
    else
        Re_i.R2 = NaN;
    end

    xm_i = mean(dataCalc_i);
    tm_i = mean(dataReal_i);
    cor_den_i = sqrt(sum((dataCalc_i-xm_i).^2) * sum((dataReal_i-tm_i).^2));
    if cor_den_i > 0
        Re_i.COR = sum((dataCalc_i-xm_i).*(dataReal_i-tm_i)) / cor_den_i;
    else
        Re_i.COR = NaN;
    end

    Re_all{kk} = Re_i;

    fprintf('\n[%s]\n', pairName{kk});
    fprintf('SSE  = %.10g\n', Re_i.SSE);
    fprintf('MSE  = %.10g\n', Re_i.MSE);
    fprintf('RMSE = %.10g\n', Re_i.RMSE);
    fprintf('MAE  = %.10g\n', Re_i.MAE);
    fprintf('R2   = %.10g\n', Re_i.R2);
    fprintf('COR  = %.10g\n', Re_i.COR);
end

Re_ws_org = Re_all{1};
Re_ws_mod = Re_all{2};
Re_TI_org = Re_all{3};
Re_TI_mod = Re_all{4};
% ================================================================================

%h_ABL=850;
z_0=0.034;
kar=0.4;
uxin=0.433;
%uxin=0.34418812397;
I_110=0.1254;
alpha=1/log10(110/z_0);
cmu=0.04343221;
z_obj=0:0.1:1700;
u_obj=uxin/kar*log((z_obj+z_0)/z_0);
%k_obj=uxin*uxin/sqrt(cmu)*(1-z_obj/h_ABL).^2.0;
I_obj=I_110*(z_obj/110).^(-alpha-0.05);

figure(1)
plot(Umag_mean2_exp,z_exp,'ok');
hold on
plot(u_obj,z_obj,'-b');
hold on
plot(Umag_mean1,x,'-g');
hold on
plot(Umag_mean_org,z_simu,'-r');
hold on
plot(Umag_mean_mod,z_simu,'--m');
 %hold on 
%plot(Umag_mean_mod,z_exp,'og'); 

xlabel('wind speed');
ylabel('Height(m)');
title('wind speed in 弥勒20230917 23:00-24:00');
%legend('radir','WRF','MMC DDES','MMC DDES modify');
legend('radir 1h avg','fit','WRF 1h avg','MMC DDES org','MMC DDES mod');
axis([0 30 0 1700]);

figure(5)
%plot(u_obj,z_obj,'-b');
%hold on
plot(Dir_yy,x,'-r');
%plot(umag_mean,z_simu,'-r');
%hold on
%plot(umag_mean_b,z_simu,'-g');
hold on
plot(Dir_yy_mmc,z_simu,'-g');
%plot(umag_mean,z_simu,'-r');
%hold on
%plot(umag_mean_b,z_simu,'-g');
hold on
plot(DIR_exp_mean,z_exp,'ok');
 

xlabel('wind direction');
ylabel('Height(m)');
title('wind speed in 弥勒20230917 23:00-24:00');
%legend('radir','WRF','MMC DDES','MMC DDES modify');
legend('WRF 1h avg','MMC DDES','radir 1h avg');
axis([0 360 0 1700]);


figure(8)
%plot(u_obj,z_obj,'-b');
%hold on
plot(Dir_yy,x,'-r');
%plot(umag_mean,z_simu,'-r');
%hold on
%plot(umag_mean_b,z_simu,'-g');
hold on
plot(Dir_yy_mmc,z_simu,'-g');
%plot(umag_mean,z_simu,'-r');
%hold on
%plot(umag_mean_b,z_simu,'-g');
hold on
plot(DIR_exp_mean,z_exp,'ok');
 

xlabel('wind direction');
ylabel('Height(m)');
title('wind speed in 弥勒20230917 23:00-24:00');
%legend('radir','WRF','MMC DDES','MMC DDES modify');
legend('WRF 1h avg','MMC DDES','radir 1h avg');
axis([0 360 0 200]);
 figure(6)
 plot(TKE_mean2,z_simu,'-r');
 hold on
 plot(TKE_mean2_exp,z_exp,'ok');
hold on
plot(data_tke,x,'-g');

 xlabel('TKE');
ylabel('Height(m)');
title('TKE in 弥勒20230917 23:00-24:00');
 legend('MMC DDES','radir','WRF');
 axis([0 10 0 1700]);
 figure(7)
 plot(TKE_mean2,z_simu,'-r');
 hold on
 plot(TKE_mean2_exp,z_exp,'ok');
hold on
plot(data_tke,x,'-g');

 xlabel('TKE');
ylabel('Height(m)');
title('TKE in 弥勒20230917 23:00-24:00');
 legend('MMC DDES','radir','WRF');
 axis([0 10 0 200]);

figure(2)
plot(Umag_mean2_exp,z_exp,'ok');
% ---- add horizontal error bars for EXP wind speed (±Sigma_exp) ----
hold on;

% If Sigma_exp is a scalar, expand to vector
if isscalar(Sigma_exp)
    Sigma_exp = Sigma_exp * ones(size(z_exp));
end

capLen = 1.5;   % "cap" length in y-direction (same unit as z_exp, e.g., meters)
for i = 1:length(z_exp)
    xL = Umag_mean2_exp(i) - Sigma_exp(i);
    xR = Umag_mean2_exp(i) + Sigma_exp(i);
    y  = z_exp(i);

    % main horizontal line
    plot([xL xR], [y y], 'k-', 'LineWidth', 1);

    % end caps (vertical small lines)
    plot([xL xL], [y-capLen y+capLen], 'k-', 'LineWidth', 1);
    plot([xR xR], [y-capLen y+capLen], 'k-', 'LineWidth', 1);
end
plot(u_obj,z_obj,'-b');
hold on
plot(Umag_mean1,x,'-g');
hold on
plot(Umag_mean_org,z_simu,'-r');
hold on
plot(Umag_mean_mod,z_simu,'--m');
 %hold on 
%plot(Umag_mean_mod,z_exp,'og'); 

xlabel('wind speed');
ylabel('Height(m)');
title('wind speed in 弥勒20230917 23:00-24:00');
%legend('radir','WRF','MMC DDES','MMC DDES modify');
legend('radir 1h avg','fit','WRF 1h avg','MMC DDES org','MMC DDES mod');
axis([0 30 0 200]);

figure(3)
plot(I_org,z_simu,'-r');
hold on
plot(I_mod,z_simu,'--m');
hold on
plot(I_exp_3c,z_exp,'ok');
hold on
plot(I_exp_speed,z_exp,'-k');
hold on 
plot(I_obj,z_obj,'-b');

xlabel('TI');
ylabel('Height(m)');
title('TI in 弥勒20230917 23:00-24:00');
legend('MMC DDES org','MMC DDES mod','radir TI 3c','radir TI speed','fit');
axis([0 2 0 1700]);

figure(4)
plot(I_org,z_simu,'-r');
hold on
plot(I_mod,z_simu,'--m');
hold on
plot(I_exp_3c,z_exp,'ok');
hold on
plot(I_exp_speed,z_exp,'-k');
hold on 
plot(I_obj,z_obj,'-b');

xlabel('TI');
ylabel('Height(m)');
title('TI in 弥勒20230917 23:00-24:00');
legend('MMC DDES org','MMC DDES mod','radir TI 3c','radir TI speed','fit');
axis([0 0.30 0 200]);