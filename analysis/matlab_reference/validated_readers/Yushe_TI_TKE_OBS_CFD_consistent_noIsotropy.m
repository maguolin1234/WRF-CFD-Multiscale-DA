
close all;
clear all;
clc;

data_U=load('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\t0001.d04.UU');
data_V=load('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\t0001.d04.VV');
data_W=load('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\t0001.d04.WW');
data_Z=load('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\zz.txt');
data_hgt=load('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\hgt.txt');
data_time=data_U(:,1);
[m,n]=size(data_U);

x=data_Z-data_hgt;
u=data_U(:,2:n);
v=data_V(:,2:n);
w=data_W(:,2:n);

%Umag_time=sqrt(u.^2+v.^2+w.^2); 
Umag_time=sqrt(u.^2+v.^2); 
 
time_start=(27.5-8)*1620;
time_end=(28.5-8)*1620;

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
Dir_yy_wrf=mod(270-atan2(windspeed_v_mean,windspeed_u_mean)/pi*180,360);

% ===================== WRF TKE from NCL-exported files =====================
% These files are exported by z_last_all_test1.ncl and are located in the LES case folder:
%   z_t001_tke(.txt)        : WRF TKE profile
%   z_t001_tke_zagl(.txt)   : matched AGL height for TKE profile
%   z_t001_tke_source(.txt) : source variable name, e.g., TKE_PBL/TKE/QKE_div2
wrf_tke_dir = 'C:\PAPER2_TOOLS\tian\shujuchuli\GW\turbulentinlet\yushe_2022_12_17_03_30__k_les';

wrf_tke_file = fullfile(wrf_tke_dir, 'z_t001_tke');
if exist([wrf_tke_file '.txt'], 'file')
    wrf_tke_file = [wrf_tke_file '.txt'];
end

wrf_tke_zagl_file = fullfile(wrf_tke_dir, 'z_t001_tke_zagl');
if exist([wrf_tke_zagl_file '.txt'], 'file')
    wrf_tke_zagl_file = [wrf_tke_zagl_file '.txt'];
end

wrf_tke_source_file = fullfile(wrf_tke_dir, 'z_t001_tke_source');
if exist([wrf_tke_source_file '.txt'], 'file')
    wrf_tke_source_file = [wrf_tke_source_file '.txt'];
end

if exist(wrf_tke_file, 'file') && exist(wrf_tke_zagl_file, 'file')
    data_tke = load(wrf_tke_file);
    data_tke_zagl = load(wrf_tke_zagl_file);
    data_tke = data_tke(:);
    data_tke_zagl = data_tke_zagl(:);
    wrf_tke_label = 'WRF NCL TKE';

    if exist(wrf_tke_source_file, 'file')
        fid_tke = fopen(wrf_tke_source_file, 'r');
        if fid_tke > 0
            wrf_tke_source = fgetl(fid_tke);
            fclose(fid_tke);
            disp(['[OK] WRF TKE source variable: ' wrf_tke_source]);
        end
    end
else
    % Fallback only when NCL-exported files are not found.
    % This is not the preferred method; it estimates TKE from time variation of u/v/w.
    warning('NCL-exported WRF TKE files were not found. Fallback to proxy TKE from WRF u/v/w std.');
    data_tke = 0.5*(std(windspeed_u,1).^2 + std(windspeed_v,1).^2 + std(windspeed_w,1).^2);
    data_tke = data_tke(:);
    data_tke_zagl = x(:);
    wrf_tke_label = 'WRF proxy';
end

% Safety check: make WRF TKE and height vectors have the same length.
if length(data_tke) ~= length(data_tke_zagl)
    nmin_tke = min(length(data_tke), length(data_tke_zagl));
    warning('WRF TKE and TKE-height lengths are different. Truncated both to the shorter length.');
    data_tke = data_tke(1:nmin_tke);
    data_tke_zagl = data_tke_zagl(1:nmin_tke);
end
% ===========================================================================

U=csvread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\turbulentinlet\yushe_2022_12_17_03_30__k_les\new\sets\2990\radir_U_UMean.csv',1,0);
R=csvread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\turbulentinlet\yushe_2022_12_17_03_30__k_les\new\sets\2990\radir_RMean_uuMean_uuRTotal.csv',1,0);
 
[m1,n1]=size(U);
[m2,n2]=size(R);
z_simu=U(:,1)-U(1,1);

u_mean=U(:,5);
v_mean=U(:,6);
w_mean=U(:,7);

Umag_mean=sqrt(u_mean.^2+v_mean.^2);
Dir_yy_mmc=mod(270-atan2(v_mean,u_mean)/pi*180,360); 

uu_mean=R(:,8);
 vv_mean=R(:,11);
 ww_mean=R(:,13);
% 
 R11_mean=R(:,2);
 R22_mean=R(:,5);
 R33_mean=R(:,7);
% 
 uuR_mean=R(:,14);
 uvR_mean=R(:,15);
 vvR_mean=R(:,17);
 wwR_mean=R(:,19);

% ===================== MMC/CFD TI and TKE: same definition as OBS =====================
% OBS provides horizontal wind-speed SD and vertical-velocity SD, but not
% separate u' and v' SD. Therefore, compare both OBS and CFD using the same
% two measurable fluctuation components:
%   (1) horizontal fluctuation along the local mean horizontal-wind direction
%   (2) vertical fluctuation w'
% No isotropic-turbulence assumption is used.
%
% Project the CFD horizontal Reynolds-stress tensor onto the local mean-wind
% direction e_h = (u_bar, v_bar)/U_h:
U_h_safe = max(Umag_mean, eps);
e_hx = u_mean ./ U_h_safe;
e_hy = v_mean ./ U_h_safe;

sigmaH2_cfd = e_hx.^2 .* uuR_mean ...
             + 2 .* e_hx .* e_hy .* uvR_mean ...
             + e_hy.^2 .* vvR_mean;
sigmaH2_cfd = max(sigmaH2_cfd, 0);
sigmaW2_cfd = max(wwR_mean, 0);

sigmaH_cfd = sqrt(sigmaH2_cfd);

% Longitudinal/horizontal turbulence intensity, directly comparable with
% OBS ws_SD / ws_Avg.
I = sigmaH_cfd ./ U_h_safe;

% Two-component TKE using exactly the components available in OBS.
TKE_mean2 = 0.5 * (sigmaH2_cfd + sigmaW2_cfd);
% ================================================================================

%wind speed exp
u_exp_40=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','H2:H144');
u_std_40=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','I2:I144');
dir_exp_40=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','L2:L144');
z_exp_40=40;
w_exp_40=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','M2:M144');
w_std_40=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','N2:N144');
u_exp_44=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','R2:R144');
u_std_44=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','S2:S144');
dir_exp_44=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','V2:V144');
z_exp_44=44;
w_exp_44=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','W2:W144');
w_std_44=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','X2:X144');
u_exp_47=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','AB2:AB144');
u_std_47=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','AC2:AC144');
dir_exp_47=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','AF2:AF144');
z_exp_47=47;
w_exp_47=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','AG2:AG144');
w_std_47=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','AH2:AH144');
u_exp_58=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','AL2:AL144');
u_std_58=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','AM2:AM144');
dir_exp_58=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','AP2:AP144');
z_exp_58=58;
w_exp_58=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','AQ2:AQ144');
w_std_58=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','AR2:AR144');
u_exp_61=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','AV2:AV144');
u_std_61=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','AW2:AW144');
dir_exp_61=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','AZ2:AZ144');
z_exp_61=61;
w_exp_61=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','BA2:BA144');
w_std_61=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','BB2:BB144');
u_exp_73=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','BF2:BF144');
u_std_73=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','BG2:BG144');
dir_exp_73=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','BJ2:BJ144');
z_exp_73=73;
w_exp_73=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','BK2:BK144');
w_std_73=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','BL2:BL144');
u_exp_91=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','BP2:BP144');
u_std_91=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','BQ2:BQ144');
dir_exp_91=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','BT2:BT144');
z_exp_91=91;
w_exp_91=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','BU2:BU144');
w_std_91=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','BV2:BV144');
u_exp_101=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','BZ2:BZ144');
u_std_101=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','CA2:CA144');
dir_exp_101=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','CD2:CD144');
z_exp_101=101;
w_exp_101=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','CE2:CE144');
w_std_101=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','CF2:CF144');
u_exp_113=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','CJ2:CJ144');
u_std_113=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','CK2:CK144');
dir_exp_113=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','CN2:CN144');
z_exp_113=113;
w_exp_113=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','CO2:CO144');
w_std_113=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','CP2:CP144');
u_exp_121=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','CT2:CT144');
u_std_121=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','CU2:CU144');
dir_exp_121=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','CX2:CX144');
z_exp_121=121;
w_exp_121=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','CY2:CY144');
w_std_121=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','CZ2:CZ144');
u_exp_135=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','DD2:DD144');
u_std_135=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','DE2:DE144');
dir_exp_135=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','DH2:DH144');
z_exp_135=135;
w_exp_135=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','DI2:DI144');
w_std_135=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','DJ2:DJ144');
u_exp_143=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','DN2:DN144');
u_std_143=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','DO2:DO144');
dir_exp_143=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','DR2:DR144');
z_exp_143=143;
w_exp_143=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','DS2:DS144');
w_std_143=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','DT2:DT144');
HH=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','DZ2:DZ144');
MM=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','EA2:EA144');
SS=xlsread('C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_meso_15_18\last\山西榆社20221216.xlsx','山西榆社20221216','EB2:EB144');

data_time_exp=HH+MM/60+SS/3600;


wind_speed_exp=[u_exp_40 u_exp_44 u_exp_47 u_exp_58 u_exp_61 u_exp_73 u_exp_91 u_exp_101 u_exp_113 u_exp_121 u_exp_135 u_exp_143];
wind_speed_std=[u_std_40 u_std_44 u_std_47 u_std_58 u_std_61 u_std_73 u_std_91 u_std_101 u_std_113 u_std_121 u_std_135 u_std_143];
vertical_speed_exp=[w_exp_40 w_exp_44 w_exp_47 w_exp_58 w_exp_61 w_exp_73 w_exp_91 w_exp_101 w_exp_113 w_exp_121 w_exp_135 w_exp_143];
vertical_speed_std=[w_std_40 w_std_44 w_std_47 w_std_58 w_std_61 w_std_73 w_std_91 w_std_101 w_std_113 w_std_121 w_std_135 w_std_143];
wind_direction_exp=[dir_exp_40 dir_exp_44 dir_exp_47 dir_exp_58 dir_exp_61 dir_exp_73 dir_exp_91 dir_exp_101 dir_exp_113 dir_exp_121 dir_exp_135 dir_exp_143];
z_exp=[z_exp_40 z_exp_44 z_exp_47 z_exp_58 z_exp_61 z_exp_73 z_exp_91 z_exp_101 z_exp_113 z_exp_121 z_exp_135 z_exp_143];

time_start_exp= 25-1;%49391-13; %56447-13;%52919-13;%49391-13;
time_end_exp= 31-1; %52919-13;%59975-13;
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
W_exp=vertical_speed_exp(time_start_exp:time_end_exp,:);
DIR_exp=wind_direction_exp(time_start_exp:time_end_exp,:);
Umag_std=wind_speed_std(time_start_exp:time_end_exp,:);
W_std=vertical_speed_std(time_start_exp:time_end_exp,:);

% ===================== EXP statistics and error bars =====================
% The Excel file contains both wind-speed averages and ws_SD columns.
% For the mean wind-speed profile, use the temporal standard deviation of
% selected records as the horizontal error bar. If you prefer the average
% of the original ws_SD columns, change exp_ws_err = Sigma_exp_time to
% exp_ws_err = Umag_std_mean.
Umag_mean2_exp = mean(Umag_exp);
Sigma_exp_time = std(Umag_exp,1);        % std of selected wind-speed records
Umag_std_mean  = mean(Umag_std);         % mean of ws_SD columns from Excel
exp_ws_err     = Sigma_exp_time;         % default error bar for wind-speed plots

% ===================== OBS TI and TKE: same definition as MMC/CFD =====================
% Horizontal TI uses the measured horizontal wind-speed SD divided by the
% measured mean horizontal wind speed. This is directly matched by the CFD
% longitudinal fluctuation projected onto the local mean-wind direction.
U_exp_safe   = max(Umag_exp, eps);
TI_exp_each  = Umag_std ./ U_exp_safe;
I_exp        = mean(TI_exp_each);
I_exp_err    = std(TI_exp_each,1);

% Two-component TKE from the two fluctuation components actually measured:
% horizontal wind-speed fluctuation + vertical-velocity fluctuation.
% No isotropic-turbulence assumption is used.
TKE_exp_each  = 0.5 * (Umag_std.^2 + W_std.^2);
TKE_mean2_exp = mean(TKE_exp_each);
TKE_exp_err   = std(TKE_exp_each,1);
% ======================================================================================

% Circular mean/std for wind direction, avoiding 0/360-degree averaging errors.
DIR_exp_rad = DIR_exp*pi/180;
DIR_sin_mean = mean(sin(DIR_exp_rad));
DIR_cos_mean = mean(cos(DIR_exp_rad));
DIR_exp_mean = mod(atan2(DIR_sin_mean,DIR_cos_mean)*180/pi,360);
DIR_Rbar = sqrt(DIR_sin_mean.^2 + DIR_cos_mean.^2);
DIR_Rbar(DIR_Rbar < eps) = eps;
DIR_Rbar(DIR_Rbar > 1) = 1;
DIR_exp_err = sqrt(-2*log(DIR_Rbar))*180/pi;
% ==========================================================================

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


%h_ABL=850;
z_0=0.0624;
kar=0.4;
%uxin=0.433;
u_91=2.46;
uxin=u_91*kar/log((91+z_0)/z_0);
I_91=0.2260;
alpha=1/log10(91/z_0);
%cmu=0.04343221;
z_obj=0:0.1:1500;
u_obj=uxin/kar*log((z_obj+z_0)/z_0);
%k_obj=uxin*uxin/sqrt(cmu)*(1-z_obj/h_ABL).^2.0;
I_obj=I_91*(z_obj/91).^(-alpha-0.05);

% ===================== Small edit: make this script output 8 figures =====================
% Figure layout follows data_load_v0_org_windshear_1h_6600_7200.m:
% 1 WS full height; 2 WS 0-200 m; 3 TI full height; 4 TI 0-200 m;
% 5 WD full height; 6 TKE full height; 7 TKE 0-200 m; 8 WD 0-200 m.
%
% New in this version:
%   EXP wind-speed, TI, wind-direction, and proxy-TKE horizontal error bars
%   are added. The wind-speed error bar is exp_ws_err = Sigma_exp_time by
%   default, i.e., the temporal standard deviation of selected EXP records.

capLen = 1.5;     % vertical cap length for horizontal error bars, unit: m

% ---------------- Figure 1: wind speed, full height ----------------
figure(1)
h_exp_ws = plot(Umag_mean2_exp,z_exp,'ok');
hold on
for i = 1:length(z_exp)
    xL = Umag_mean2_exp(i) - exp_ws_err(i);
    xR = Umag_mean2_exp(i) + exp_ws_err(i);
    y0 = z_exp(i);
    plot([xL xR],[y0 y0],'k-','LineWidth',1);
    plot([xL xL],[y0-capLen y0+capLen],'k-','LineWidth',1);
    plot([xR xR],[y0-capLen y0+capLen],'k-','LineWidth',1);
end
h_fit = plot(u_obj,z_obj,'-b');
h_wrf = plot(Umag_mean1,x,'-g');
h_mmc = plot(Umag_mean,z_simu,'-r');

xlabel('wind speed');
ylabel('Height(m)');
title('wind speed in Yushe 20221216 03:30-03:40');
legend([h_exp_ws h_fit h_wrf h_mmc], 'radir avg +/- std','fit','WRF avg','MMC DDES');
axis([0 30 0 1500]);

% ---------------- Figure 5: wind direction, full height ----------------
figure(5)
h_wrf_wd = plot(Dir_yy_wrf,x,'-r');
hold on
h_mmc_wd = plot(Dir_yy_mmc,z_simu,'-g');
h_exp_wd = plot(DIR_exp_mean,z_exp,'ok');
for i = 1:length(z_exp)
    xL = max(DIR_exp_mean(i) - DIR_exp_err(i),0);
    xR = min(DIR_exp_mean(i) + DIR_exp_err(i),360);
    y0 = z_exp(i);
    plot([xL xR],[y0 y0],'k-','LineWidth',1);
    plot([xL xL],[y0-capLen y0+capLen],'k-','LineWidth',1);
    plot([xR xR],[y0-capLen y0+capLen],'k-','LineWidth',1);
end

xlabel('wind direction');
ylabel('Height(m)');
title('wind direction in Yushe 20221216 03:30-03:40');
legend([h_wrf_wd h_mmc_wd h_exp_wd], 'WRF avg','MMC DDES','radir avg +/- circ std');
axis([0 360 0 1500]);

% ---------------- Figure 8: wind direction, 0-200 m ----------------
figure(8)
h_wrf_wd2 = plot(Dir_yy_wrf,x,'-r');
hold on
h_mmc_wd2 = plot(Dir_yy_mmc,z_simu,'-g');
h_exp_wd2 = plot(DIR_exp_mean,z_exp,'ok');
for i = 1:length(z_exp)
    xL = max(DIR_exp_mean(i) - DIR_exp_err(i),0);
    xR = min(DIR_exp_mean(i) + DIR_exp_err(i),360);
    y0 = z_exp(i);
    plot([xL xR],[y0 y0],'k-','LineWidth',1);
    plot([xL xL],[y0-capLen y0+capLen],'k-','LineWidth',1);
    plot([xR xR],[y0-capLen y0+capLen],'k-','LineWidth',1);
end

xlabel('wind direction');
ylabel('Height(m)');
title('wind direction in Yushe 20221216 03:30-03:40');
legend([h_wrf_wd2 h_mmc_wd2 h_exp_wd2], 'WRF avg','MMC DDES','radir avg +/- circ std');
axis([0 360 0 200]);

% ---------------- Figure 6: TKE, full height ----------------
figure(6)
h_mmc_tke = plot(TKE_mean2,z_simu,'-r');
hold on
h_exp_tke = plot(TKE_mean2_exp,z_exp,'ok');
for i = 1:length(z_exp)
    xL = TKE_mean2_exp(i) - TKE_exp_err(i);
    xR = TKE_mean2_exp(i) + TKE_exp_err(i);
    if xL < 0
        xL = 0;
    end
    y0 = z_exp(i);
    plot([xL xR],[y0 y0],'k-','LineWidth',1);
    plot([xL xL],[y0-capLen y0+capLen],'k-','LineWidth',1);
    plot([xR xR],[y0-capLen y0+capLen],'k-','LineWidth',1);
end
h_wrf_tke = plot(data_tke,data_tke_zagl,'-g');

xlabel('2-component TKE (m^2/s^2)');
ylabel('Height(m)');
title('TKE in Yushe 20221216 03:30-03:40');
legend([h_mmc_tke h_exp_tke h_wrf_tke], 'MMC DDES 2C TKE','radir 2C TKE +/- std',wrf_tke_label);
axis([0 10 0 1500]);

% ---------------- Figure 7: TKE, 0-200 m ----------------
figure(7)
h_mmc_tke2 = plot(TKE_mean2,z_simu,'-r');
hold on
h_exp_tke2 = plot(TKE_mean2_exp,z_exp,'ok');
for i = 1:length(z_exp)
    xL = TKE_mean2_exp(i) - TKE_exp_err(i);
    xR = TKE_mean2_exp(i) + TKE_exp_err(i);
    if xL < 0
        xL = 0;
    end
    y0 = z_exp(i);
    plot([xL xR],[y0 y0],'k-','LineWidth',1);
    plot([xL xL],[y0-capLen y0+capLen],'k-','LineWidth',1);
    plot([xR xR],[y0-capLen y0+capLen],'k-','LineWidth',1);
end
h_wrf_tke2 = plot(data_tke,data_tke_zagl,'-g');

xlabel('2-component TKE (m^2/s^2)');
ylabel('Height(m)');
title('TKE in Yushe 20221216 03:30-03:40');
legend([h_mmc_tke2 h_exp_tke2 h_wrf_tke2], 'MMC DDES 2C TKE','radir 2C TKE +/- std',wrf_tke_label);
axis([0 10 0 200]);

% ---------------- Figure 2: wind speed, 0-200 m ----------------
figure(2)
h_exp_ws2 = plot(Umag_mean2_exp,z_exp,'ok');
hold on
for i = 1:length(z_exp)
    xL = Umag_mean2_exp(i) - exp_ws_err(i);
    xR = Umag_mean2_exp(i) + exp_ws_err(i);
    y0 = z_exp(i);
    plot([xL xR],[y0 y0],'k-','LineWidth',1);
    plot([xL xL],[y0-capLen y0+capLen],'k-','LineWidth',1);
    plot([xR xR],[y0-capLen y0+capLen],'k-','LineWidth',1);
end
h_fit2 = plot(u_obj,z_obj,'-b');
h_wrf2 = plot(Umag_mean1,x,'-g');
h_mmc2 = plot(Umag_mean,z_simu,'-r');

xlabel('wind speed');
ylabel('Height(m)');
title('wind speed in Yushe 20221216 03:30-03:40');
legend([h_exp_ws2 h_fit2 h_wrf2 h_mmc2], 'radir avg +/- std','fit','WRF avg','MMC DDES');
axis([0 30 0 200]);

% ---------------- Figure 3: TI, full height ----------------
figure(3)
h_mmc_ti = plot(I,z_simu,'-r');
hold on
h_exp_ti = plot(I_exp,z_exp,'ok');
for i = 1:length(z_exp)
    xL = I_exp(i) - I_exp_err(i);
    xR = I_exp(i) + I_exp_err(i);
    if xL < 0
        xL = 0;
    end
    y0 = z_exp(i);
    plot([xL xR],[y0 y0],'k-','LineWidth',1);
    plot([xL xL],[y0-capLen y0+capLen],'k-','LineWidth',1);
    plot([xR xR],[y0-capLen y0+capLen],'k-','LineWidth',1);
end
h_fit_ti = plot(I_obj,z_obj,'-b');

xlabel('TI');
ylabel('Height(m)');
title('TI in Yushe 20221216 03:30-03:40');
legend([h_mmc_ti h_exp_ti h_fit_ti], 'MMC DDES longitudinal TI','radir horizontal TI +/- std','fit');
axis([0 2 0 1500]);

% ---------------- Figure 4: TI, 0-200 m ----------------
figure(4)
h_mmc_ti2 = plot(I,z_simu,'-r');
hold on
h_exp_ti2 = plot(I_exp,z_exp,'ok');
for i = 1:length(z_exp)
    xL = I_exp(i) - I_exp_err(i);
    xR = I_exp(i) + I_exp_err(i);
    if xL < 0
        xL = 0;
    end
    y0 = z_exp(i);
    plot([xL xR],[y0 y0],'k-','LineWidth',1);
    plot([xL xL],[y0-capLen y0+capLen],'k-','LineWidth',1);
    plot([xR xR],[y0-capLen y0+capLen],'k-','LineWidth',1);
end
h_fit_ti2 = plot(I_obj,z_obj,'-b');

xlabel('TI');
ylabel('Height(m)');
title('TI in Yushe 20221216 03:30-03:40');
legend([h_mmc_ti2 h_exp_ti2 h_fit_ti2], 'MMC DDES longitudinal TI','radir horizontal TI +/- std','fit');
axis([0 2 0 200]);

% ---------------- Error calculation, keep original function ----------------
yy1=interp1(z_simu,Umag_mean,z_exp,'spline');
yy1_error=yy1-Umag_mean2_exp;
yy1_relative_error=(yy1-Umag_mean2_exp)./Umag_mean2_exp;
yy1_error_mean=mean(yy1_error);
yy1_relative_error_mean=mean(yy1_relative_error);

yy001=yy1;
uu001=Umag_mean2_exp;
Re_ws1 = calcE(yy001,uu001);

yy2=interp1(z_simu,I,z_exp,'spline');
yy2_error=yy2-I_exp;
yy2_relative_error=(yy2-I_exp)./I_exp;
yy2_error_mean=mean(yy2_error);
yy2_relative_error_mean=mean(yy2_relative_error);

yy002=yy2;
uu002=I_exp;
Re_ws2 = calcE(yy002,uu002);
% ================================================================================

