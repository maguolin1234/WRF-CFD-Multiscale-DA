function windshear_4_5_lag_corrected_manual_checked
% R2014a-compatible version. Run by typing: windshear_4_5_lag_corrected_manual
close all;
clc;

%% ========================================================================
%  Modified script:
%  1) LES/DDES profiles are read from 6 sets, each set = 10 min.
%  2) Profiles are plotted for each 10-min period plus one 1-hour average.
%  3) OBS uncertainty/error bars are plotted.
%  4) All figures are saved into one output folder.
%  5) Metrics are calculated for each profile figure and for height-wise
%     time-series comparison: MAE, MBE, RMSE, R, R2, N.
%  6) Height-wise fluctuations of wind speed, wind direction, and TKE are
%     plotted by reading RADIR*.csv files, e.g. RADIR40.csv.
%  7) WRF wind-speed and wind-direction time series are also added to
%     the height-wise fluctuation plots and metrics.
%  8) LES/DDES time lag relative to OBS is estimated using robust anomaly
%     cross-correlation of wind-speed fluctuations. Positive lag means
%     LES/DDES is delayed and should be shifted earlier.
%  9) This corrected version adds lag-corrected LES/DDES curves to both
%     profile plots and time-series plots, and outputs before/after metrics.
% 10) A unified lag is specified manually and used consistently by both
%     corrected profile plots and corrected time-series plots.
% 11) After shifting LES/DDES earlier, only the overlapped time segment is
%     used for corrected metrics/profile averaging.
% 10) For all time-series figures, legends are placed on the right side
%     outside the axes so they do not block the plotted curves.
%
%  Note:
%  - Keep RADIR40.csv, RADIR60.csv, ... in radirFolder.
%  - Keep the OBS Excel file in obsFile, or change obsFile to your full path.
%  - If your LES set numbers are different, only modify lesSetIds below.
%% ========================================================================

%% --------------------- user settings ------------------------------------
caseTitle = 'Mile 2023-09-17 04:00-05:00';

% WRF / mesoscale data
wrfRoot = 'C:\PAPER2_DATA\tian\shujuchuli\GW\nudging\mile\meso\mile2_SRTM_200m_with_nudging';
data_U   = load(fullfile(wrfRoot,'last1','t001.d04.UU'));
data_V   = load(fullfile(wrfRoot,'last1','t001.d04.VV'));
data_W   = load(fullfile(wrfRoot,'last1','t001.d04.WW'));
data_Z   = load(fullfile(wrfRoot,'last1','zz.txt'));
data_hgt = load(fullfile(wrfRoot,'last1','hgt.txt'));
data_tke = load(fullfile(wrfRoot,'tke20.txt'));

% LES/DDES data: requested sets. Each set is a 10-min averaged profile.
% IMPORTANT time mapping from your note:
%   code time 3600 s = Beijing time 2023-09-17 04:00.
%   set 3590 represents the average over 3000-3600 s.
%   set 4190 represents the average over 3600-4200 s, etc.
%   set 5990 may not exist; the script checks and skips missing sets.
lesRoot = 'C:\PAPER2_DATA\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf_da_cfd\sets';
lesSetIds = [3590 4190 4790 5390 5990 6590 7190];
lesSetEndSec = [3600 4200 4800 5400 6000 6600 7200];
lesBlockStartSec = lesSetEndSec - 600;
lesBlockEndSec = lesSetEndSec;
lesBlockCenterAbsSec = 0.5*(lesBlockStartSec + lesBlockEndSec);
targetStartSec = 3600;   % Beijing 04:00 in RADIR/code time
targetEndSec   = 7200;   % Beijing 05:00 in RADIR/code time
targetDurationSec = targetEndSec - targetStartSec;
lesBlockCenterRelSec = lesBlockCenterAbsSec - targetStartSec;
lesPeriodLabels = {'3000-3600s','3600-4200s','4200-4800s','4800-5400s','5400-6000s','6000-6600s','6600-7200s'};

% OBS Excel file. First try the file in the current folder, then fallback.
obsFile = '弥勒20230917.xlsx';
if ~exist(obsFile,'file')
    obsFile = 'C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx';
end
obsSheet = '弥勒20230917';

% RADIR instantaneous point time-series files, e.g. RADIR40.csv.
% Put RADIR40.csv, RADIR60.csv, ... in this folder.
radirFolder = pwd;
% RADIR40.csv uses t = 3600 as Beijing time 2023-09-17 04:00.
% Therefore the 04:00-05:00 fluctuation comparison should read 3600-7200 s.
% The script shifts this interval back to 0-60 min only for plotting.
radirTimeRange = [targetStartSec targetEndSec];

% Time-lag estimation setting for LES/DDES relative to OBS.
% Positive lag means LES/DDES is delayed relative to OBS.
% Because LES/DDES is expected to arrive later than OBS, only positive lag is searched here.
% For example, lag = 180 s means LES/DDES should be shifted 180 s earlier.
% Lag is estimated mainly from wind-speed fluctuation anomalies, not raw mean values.
lagSearchRangeSec = [0 1800];    % only used for reference lag-scan output
lagStepSec = 10;
lagSmoothWindowSec = 60;         % smooth high-frequency noise before lag scan
minOverlapRatio = 0.50;          % avoid large-lag edge solutions with too little overlap
minReliableScore = 0.30;         % R below this is treated as weak/unreliable
plotLagCorrectedLES = true;

% ===== Manual unified lag used for correction =====
% Positive lag means LES/DDES is delayed relative to OBS.
% The corrected time-series and corrected profiles BOTH use this same lag.
% Example: manualLagMin = 5 means shift LES/DDES 5 minutes earlier.
% If only 04:00-05:00 LES data are available, the corrected 1h mean uses
% the overlapped part only, e.g. 5-min lag -> 55-min average.
useManualLagForCorrection = true;
manualLagMin = 10;                % <<< change this unified lag time here
manualLagSec = manualLagMin*60;

% Output folder
outDir = fullfile(pwd,'output_LES_OBS_4_5_lag_corrected_manual_checked_test');
profileDir = fullfile(outDir,'profiles');
tsDir = fullfile(outDir,'time_series');
metricDir = fullfile(outDir,'metrics');
makeDir(outDir); makeDir(profileDir); makeDir(tsDir); makeDir(metricDir);

% OBS indices for 04:00-05:00, following your original code.
time_start_exp=72012-13;
time_end_exp= 75612-13; 

% Heights
z_exp = [40 60 80 90 100 110 120 140 160 180 200 210];

% If true, OBS TKE = 0.5*(sigma_u^2 + sigma_v^2 + sigma_w^2).
% If false, OBS TKE = 0.5*(sigma_u^2 + sigma_v^2), same as the older script.
useObsWForTKE = true;

% Axis settings
cap = 5;  % error-bar cap height, in m

%% --------------------- WRF / mesoscale profiles -------------------------
data_time = data_U(:,1);
[m,n] = size(data_U);
x = data_Z - data_hgt;
x = x(:);
data_tke = data_tke(:);
data_tke = data_tke(1:min(length(data_tke),length(x)));

u = data_U(:,2:n);
v = data_V(:,2:n);
w = data_W(:,2:n);

% 04:00-05:00 local time, same logic as your original script.
time_start=(24+20-8-16)*22500+1;
time_end=(24+21-8-16)*22500-1;
wrfIdxAll = time_start:time_end;
% WRF time axis for the 04:00-05:00 fluctuation comparison.
% It is shifted to 0-60 min, same as OBS and LES/DDES.
tWRF = linspace(0,3600,length(wrfIdxAll))';

Umag_all = sqrt(u(wrfIdxAll,:).^2 + v(wrfIdxAll,:).^2);
WRF_1h.WS  = mean(Umag_all,1)';
WRF_1h.U   = mean(u(wrfIdxAll,:),1)';
WRF_1h.V   = mean(v(wrfIdxAll,:),1)';
WRF_1h.W   = mean(w(wrfIdxAll,:),1)';
WRF_1h.WD  = mod(270-atan2(WRF_1h.V,WRF_1h.U)/pi*180,360);
WRF_1h.TKE = data_tke(:);

% 6 WRF subperiods, mainly for comparing with 10-min OBS/LES profiles.
wrfBlocks = makeBlocks(wrfIdxAll,6);
for ip = 1:6
    idx = wrfBlocks{ip};
    tmpUmag = sqrt(u(idx,:).^2 + v(idx,:).^2);
    WRF_10(ip).WS = mean(tmpUmag,1)';
    WRF_10(ip).U  = mean(u(idx,:),1)';
    WRF_10(ip).V  = mean(v(idx,:),1)';
    WRF_10(ip).W  = mean(w(idx,:),1)';
    WRF_10(ip).WD = mod(270-atan2(WRF_10(ip).V,WRF_10(ip).U)/pi*180,360);
    WRF_10(ip).TKE = data_tke(:);  % if only one WRF TKE profile is available
end

%% --------------------- LES/DDES 10-min profiles -------------------------
validLES = false(size(lesSetIds));
for ip = 1:length(lesSetIds)
    setId = lesSetIds(ip);
    setFolder = fullfile(lesRoot,num2str(setId));
    Ufile = fullfile(setFolder,'radir_U_UMean.csv');
    Rfile = fullfile(setFolder,'radir_RMean_uuMean_uuRTotal.csv');

    LES_10(ip).setId = setId;
    LES_10(ip).z = [];
    LES_10(ip).u = [];
    LES_10(ip).v = [];
    LES_10(ip).w = [];
    LES_10(ip).WS = [];
    LES_10(ip).WD = [];
    LES_10(ip).TI = [];
    LES_10(ip).TKE = [];

    if ~exist(Ufile,'file') || ~exist(Rfile,'file')
        fprintf('Skip LES set %d: U/R profile file not found.\n',setId);
        continue;
    end

    Udat = csvread(Ufile,1,0);
    Rdat = csvread(Rfile,1,0);
    validLES(ip) = true;

    LES_10(ip).z = Udat(:,1)-Udat(1,1);
    LES_10(ip).u = Udat(:,5);
    LES_10(ip).v = Udat(:,6);
    LES_10(ip).w = Udat(:,7);
    LES_10(ip).WS = sqrt(LES_10(ip).u.^2 + LES_10(ip).v.^2);
    LES_10(ip).WD = mod(270-atan2(LES_10(ip).v,LES_10(ip).u)/pi*180,360);

    LES_10(ip).uuR = Rdat(:,14);
    LES_10(ip).vvR = Rdat(:,17);
    LES_10(ip).wwR = Rdat(:,19);
    LES_10(ip).Iu = sqrt(LES_10(ip).uuR ./ LES_10(ip).WS.^2);
    LES_10(ip).Iv = sqrt(LES_10(ip).vvR ./ LES_10(ip).WS.^2);
    LES_10(ip).Iw = sqrt(LES_10(ip).wwR ./ LES_10(ip).WS.^2);
    LES_10(ip).TI = sqrt(1/3*(LES_10(ip).Iu.^2 + LES_10(ip).Iv.^2 + LES_10(ip).Iw.^2));
    LES_10(ip).TKE = 0.5*(LES_10(ip).uuR + LES_10(ip).vvR + LES_10(ip).wwR);
end

% For 04:00-05:00 profiles, use only valid sets whose 10-min averaging
% interval overlaps [3600,7200] s. Set 3590 ends exactly at 3600 s and is
% therefore not used for the 04:00-05:00 mean. Missing set 5990 is skipped.
profileIdx = find(validLES & lesBlockEndSec > targetStartSec & lesBlockStartSec < targetEndSec);
profileObsBlock = round((lesBlockStartSec(profileIdx)-targetStartSec)/600) + 1;
keepProfile = profileObsBlock >= 1 & profileObsBlock <= 6;
profileIdx = profileIdx(keepProfile);
profileObsBlock = profileObsBlock(keepProfile);
if isempty(profileIdx)
    error('No valid LES set profile is available for the 04:00-05:00 period.');
end

% 1-hour LES profile = average of valid 10-min set profiles in 04:00-05:00.
z_simu = LES_10(profileIdx(1)).z;
LES_1h.z = z_simu;
LES_1h.u   = mean(cat(2,LES_10(profileIdx).u),2);
LES_1h.v   = mean(cat(2,LES_10(profileIdx).v),2);
LES_1h.w   = mean(cat(2,LES_10(profileIdx).w),2);
LES_1h.WS  = mean(cat(2,LES_10(profileIdx).WS),2);
LES_1h.WD  = meanDirection(cat(2,LES_10(profileIdx).WD),2);
LES_1h.TI  = mean(cat(2,LES_10(profileIdx).TI),2);
LES_1h.TKE = mean(cat(2,LES_10(profileIdx).TKE),2);

% LES/DDES 10-min TKE at OBS heights from radir_RMean_uuMean_uuRTotal.csv.
% This is used for time-series TKE plots and corrected TKE metrics.
lesTKEIdx = find(validLES & lesBlockCenterRelSec >= 0 & lesBlockCenterRelSec <= targetDurationSec);
lesBlockCenterSec = lesBlockCenterRelSec(lesTKEIdx)';
LES_TKE_at_obs = nan(length(lesTKEIdx),length(z_exp));
for jj = 1:length(lesTKEIdx)
    ip = lesTKEIdx(jj);
    LES_TKE_at_obs(jj,:) = interp1(LES_10(ip).z,LES_10(ip).TKE,z_exp,'linear',NaN);
end

%% --------------------- OBS data from Excel ------------------------------
% OBS columns Q:DE contain 12 heights. For each height:
% speed, direction, ux, uy, uz are the 1st, 2nd, 3rd, 4th, 5th columns
% within every 8-column group.
obsMat = xlsread(obsFile,obsSheet,'Q13:DE86411');
timeMat = xlsread(obsFile,obsSheet,'DI13:DK86411'); % HH MM SS
obsTimeHour = timeMat(:,1) + timeMat(:,2)/60 + timeMat(:,3)/3600;

wind_speed_exp     = obsMat(:,1:8:end);
wind_direction_exp = obsMat(:,2:8:end);
windspeed_u_exp    = obsMat(:,3:8:end);
windspeed_v_exp    = obsMat(:,4:8:end);
windspeed_w_exp    = obsMat(:,5:8:end);

obsIdxAll = time_start_exp:time_end_exp;
obsBlocks = makeBlocks(obsIdxAll,6);

% 1-hour OBS profiles
OBS_1h = calcObsProfile(wind_speed_exp,wind_direction_exp,windspeed_u_exp,windspeed_v_exp,windspeed_w_exp,obsIdxAll,useObsWForTKE);

% 10-min OBS profiles
for ip = 1:6
    OBS_10(ip) = calcObsProfile(wind_speed_exp,wind_direction_exp,windspeed_u_exp,windspeed_v_exp,windspeed_w_exp,obsBlocks{ip},useObsWForTKE);
end

%% --------------------- fitting reference lines --------------------------
z_0 = 0.034;
kar = 0.4;
uxin = 0.433;
I_110 = 0.1254;
alpha = 1/log10(110/z_0);
z_obj = 0:0.1:2000;
u_obj = uxin/kar*log((z_obj+z_0)/z_0);
I_obj = I_110*(z_obj/110).^(-alpha-0.05);

%% --------------------- profile plots + metrics --------------------------
% In this corrected version, corrected profile curves are built after
% estimating height-wise lag from RADIR time series. Therefore, profile
% plotting is done after the time-series lag loop.
metricsRows = {};
headers = {'Group','Figure','Variable','Model','MAE','MBE','RMSE','R','R2','N'};

%% --------------------- height-wise time-series plots + metrics ----------
tsMetricsRows = {};
lagRows = {};
lagHeaders = {'Height','Variable','LagSec','LagMin','BestScore','RMSE_after_shift','N','Reliable','Definition'};
lagPerHeightSec = nan(size(z_exp));
lagScorePerHeight = nan(size(z_exp));
radirData = struct('exists',{},'t',{},'Ux',{},'Uy',{},'Uz',{});
for iz0 = 1:length(z_exp)
    radirData(iz0).exists = false;
    radirData(iz0).t = [];
    radirData(iz0).Ux = [];
    radirData(iz0).Uy = [];
    radirData(iz0).Uz = [];
end

for iz = 1:length(z_exp)
    hgt = z_exp(iz);
    radirFile = fullfile(radirFolder,sprintf('RADIR%d.csv',hgt));

    if ~exist(radirFile,'file')
        fprintf('Skip height %dm: %s not found.\n',hgt,radirFile);
        continue;
    end

    A = csvread(radirFile,1,0);
    tRaw = A(:,1);
    UxRaw = A(:,5);
    UyRaw = A(:,6);
    UzRaw = A(:,7);

    % Read only the original 04:00-05:00 LES/DDES time range.
    % After applying a positive manual lag, the shifted curve only keeps
    % the overlapped segment. Example: lag=10 min -> corrected LES covers 0-50 min.
    radirReadEnd = radirTimeRange(2);
    keep = tRaw >= radirTimeRange(1) & tRaw <= radirReadEnd;
    tLES = tRaw(keep) - radirTimeRange(1);
    UxLES = UxRaw(keep);
    UyLES = UyRaw(keep);
    UzLES = UzRaw(keep);

    WS_LES_ts = sqrt(UxLES.^2 + UyLES.^2);
    WD_LES_ts = mod(270-atan2(UyLES,UxLES)/pi*180,360);
    plotKeepLES = tLES >= 0 & tLES <= (radirTimeRange(2)-radirTimeRange(1));

    radirData(iz).exists = true;
    radirData(iz).t = tLES;
    radirData(iz).Ux = UxLES;
    radirData(iz).Uy = UyLES;
    radirData(iz).Uz = UzLES;

    obsIdx = obsIdxAll;
    tOBS = (0:length(obsIdx)-1)';
    WS_OBS_ts = wind_speed_exp(obsIdx,iz);
    WD_OBS_ts = wind_direction_exp(obsIdx,iz);
    UxOBS_ts = windspeed_u_exp(obsIdx,iz);
    UyOBS_ts = windspeed_v_exp(obsIdx,iz);
    UzOBS_ts = windspeed_w_exp(obsIdx,iz);

    % WRF time series at the same observation height.
    % Interpolate the WRF vertical profiles to hgt for every WRF time step.
    UWRF_ts = interp1(x,u(wrfIdxAll,:)',hgt,'linear',NaN)';
    VWRF_ts = interp1(x,v(wrfIdxAll,:)',hgt,'linear',NaN)';
    WS_WRF_ts = sqrt(UWRF_ts.^2 + VWRF_ts.^2);
    WD_WRF_ts = mod(270-atan2(VWRF_ts,UWRF_ts)/pi*180,360);

    % Interpolate LES and WRF raw time series onto OBS time points for WS/WD metrics.
    WS_LES_interp = interp1(tLES,WS_LES_ts,tOBS,'linear',NaN);
    WD_LES_interp = interpDirection(tLES,WD_LES_ts,tOBS);
    WS_WRF_interp = interp1(tWRF,WS_WRF_ts,tOBS,'linear',NaN);
    WD_WRF_interp = interpDirection(tWRF,WD_WRF_ts,tOBS);

    % Estimate LES/DDES time lag relative to OBS.
    % Robust method: use wind-speed fluctuation anomalies after light smoothing.
    % Positive lag means LES/DDES is delayed and should be shifted earlier.
    lagWS = estimateLagScanRobust(tLES,WS_LES_ts,tOBS,WS_OBS_ts,lagSearchRangeSec,lagStepSec,lagSmoothWindowSec,minOverlapRatio);

    % Correction uses one manually specified unified lag for all heights.
    if useManualLagForCorrection
        lagApplySec = manualLagSec;
    else
        lagApplySec = lagWS.lagSec;
    end

    WS_LES_lag = interp1(tLES-lagApplySec,WS_LES_ts,tOBS,'linear',NaN);
    % Use the same correction lag to shift wind direction.
    WD_LES_lag = interpDirection(tLES-lagApplySec,WD_LES_ts,tOBS);

    lagRows(end+1,:) = {sprintf('%dm',hgt),'wind speed estimated',lagWS.lagSec,lagWS.lagSec/60,lagWS.score,lagWS.rmse,lagWS.N,double(lagWS.score>=minReliableScore),'estimated only; correction uses manualLagMin if enabled'};
    lagRows(end+1,:) = {sprintf('%dm',hgt),'wind speed used',lagApplySec,lagApplySec/60,NaN,NaN,NaN,1,'unified lag used for corrected time series and corrected profiles'};
    lagPerHeightSec(iz) = lagApplySec;
    lagScorePerHeight(iz) = lagWS.score;

    % 10-min LES/DDES TKE is taken directly from radir_RMean_uuMean_uuRTotal.csv
    % in each existing LES set, then interpolated to the current LiDAR height.
    % Missing set 5990 is skipped automatically.
    % Note: tBlock may have fewer points than OBS blocks, so plotting uses
    % separate x-axes: tObsBlock for OBS and tBlock for LES/DDES.
    tBlock = lesBlockCenterSec;
    TKE_LES_blk = LES_TKE_at_obs(:,iz);
    tBlockShifted = tBlock - lagApplySec;
    keepShiftTKE = tBlockShifted >= 0 & tBlockShifted <= targetDurationSec;
    [tObsBlock, TKE_OBS_blk] = blockTKEFromObs(obsBlocks,windspeed_u_exp(:,iz),windspeed_v_exp(:,iz),windspeed_w_exp(:,iz),useObsWForTKE);
    TKE_OBS_for_LES = interp1(tObsBlock,TKE_OBS_blk,tBlock,'linear',NaN);
    TKE_OBS_for_shift = interp1(tObsBlock,TKE_OBS_blk,tBlockShifted(keepShiftTKE),'linear',NaN);

    % Time-series metrics
    figName = sprintf('height_%03dm_time_series',hgt);
    tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'wind speed','WRF',WS_WRF_interp,WS_OBS_ts,false);
    tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'wind speed','LES/DDES',WS_LES_interp,WS_OBS_ts,false);
    tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'wind speed','LES/DDES lag-corrected',WS_LES_lag,WS_OBS_ts,false);
    tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'wind direction','WRF',WD_WRF_interp,WD_OBS_ts,true);
    tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'wind direction','LES/DDES',WD_LES_interp,WD_OBS_ts,true);
    tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'wind direction','LES/DDES lag-corrected',WD_LES_lag,WD_OBS_ts,true);
    tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'TKE 10min','LES/DDES',TKE_LES_blk,TKE_OBS_for_LES,false);
    tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'TKE 10min','LES/DDES lag-corrected',TKE_LES_blk(keepShiftTKE),TKE_OBS_for_shift,false);

    % Plot one figure per height: WS, WD, TKE fluctuation comparison.
    figure('Visible','off','Position',[100 100 1450 900]);

    ax1 = subplot(3,1,1);
    plot(tOBS/60,WS_OBS_ts,'k-'); hold on;
    plot(tLES(plotKeepLES)/60,WS_LES_ts(plotKeepLES),'r-');
    plot(tWRF/60,WS_WRF_ts,'b-');
    if plotLagCorrectedLES
        plot(tOBS/60,WS_LES_lag,'m--');
        legend('OBS','LES/DDES','WRF','LES/DDES shifted','Location','EastOutside');
    else
        legend('OBS','LES/DDES','WRF','Location','EastOutside');
    end
    xlabel('time (min)'); ylabel('wind speed (m/s)');
    title(sprintf('Wind-speed fluctuation at %dm, %s, LES used lag = %.1f min',hgt,caseTitle,lagApplySec/60));
    grid on;

    ax2 = subplot(3,1,2);
    plot(tOBS/60,WD_OBS_ts,'k-'); hold on;
    plot(tLES(plotKeepLES)/60,WD_LES_ts(plotKeepLES),'r-');
    plot(tWRF/60,WD_WRF_ts,'b-');
    if plotLagCorrectedLES
        plot(tOBS/60,WD_LES_lag,'m--');
        legend('OBS','LES/DDES','WRF','LES/DDES shifted','Location','EastOutside');
    else
        legend('OBS','LES/DDES','WRF','Location','EastOutside');
    end
    xlabel('time (min)'); ylabel('wind direction (deg)');
    title(sprintf('Wind-direction fluctuation at %dm, %s, LES used lag = %.1f min',hgt,caseTitle,lagApplySec/60));
    ylim([0 360]);
    grid on;

    ax3 = subplot(3,1,3);
    % Leave extra space on the right for legends so they do not block data.
    set(ax1,'Position',[0.08 0.71 0.68 0.22]);
    set(ax2,'Position',[0.08 0.40 0.68 0.22]);
    set(ax3,'Position',[0.08 0.09 0.68 0.22]);
    plot(tObsBlock/60,TKE_OBS_blk,'ko-'); hold on;
    plot(tBlock/60,TKE_LES_blk,'ro-');
    plot(tBlockShifted(keepShiftTKE)/60,TKE_LES_blk(keepShiftTKE),'mo--');
    xlabel('time (min)'); ylabel('TKE (m^2/s^2)');
    title(sprintf('10-min TKE fluctuation at %dm, %s',hgt,caseTitle));
    legend('OBS','LES/DDES','LES/DDES shifted','Location','EastOutside');
    grid on;

    saveas(gcf,fullfile(tsDir,[figName '.png']));
    saveas(gcf,fullfile(tsDir,[figName '.fig']));
    close(gcf);

    % Save lag-score curve so that the lag result can be visually checked.
    figure('Visible','off','Position',[100 100 900 500]);
    plot(lagWS.lags/60,lagWS.scores,'k-o'); hold on;
    plot(lagWS.lagSec/60,lagWS.score,'ro','MarkerFaceColor','r');
    xlabel('LES/DDES positive delay lag (min)');
    ylabel('anomaly correlation score');
    title(sprintf('Lag scan at %dm, estimated best = %.2f min, manual used = %.2f min, score = %.3f',hgt,lagWS.lagSec/60,lagApplySec/60,lagWS.score));
    grid on;
    saveas(gcf,fullfile(tsDir,[figName '_lag_scan.png']));
    saveas(gcf,fullfile(tsDir,[figName '_lag_scan.fig']));
    close(gcf);
end


%% --------------------- corrected profile plots + metrics -----------------
% Corrected profile curves are built from the 10-min set profiles only.
% TKE is taken from radir_RMean_uuMean_uuRTotal.csv; wind speed/direction/TI
% are also taken from the set profiles. Missing set 5990 is skipped.

% Plot valid 10-min profile groups with corrected curves.
for jj = 1:length(profileIdx)
    ip = profileIdx(jj);
    ib = profileObsBlock(jj);
    edgeStart = (ib-1)*600;
    edgeEnd = ib*600;
    LES_CORR_this = buildCorrectedLESProfileFromSets(z_exp,LES_10,validLES,lesBlockCenterRelSec,manualLagSec,edgeStart,edgeEnd);

    tag = sprintf('10min_%02d_%s_set%d',ib,lesPeriodLabels{ip},lesSetIds(ip));
    tag = strrep(tag,'-','_');
    titleStr = sprintf('%s, block %d, LES set %d (%s)',caseTitle,ib,lesSetIds(ip),lesPeriodLabels{ip});

    metricsRows = plotEightProfilesCorr( ...
        tag,titleStr,profileDir,metricsRows, ...
        z_exp,OBS_10(ib), ...
        x,WRF_10(ib), ...
        LES_10(ip).z,LES_10(ip), ...
        LES_CORR_this.z,LES_CORR_this, ...
        z_obj,u_obj,I_obj,cap);
end

% Plot one 1-hour profile group with corrected curves.
% If manualLagMin > 0 and only 04:00-05:00 LES sets are available, only the
% overlapped shifted set profiles are averaged. Missing 5990 is not filled.
LES_CORR_1h = buildCorrectedLESProfileFromSets(z_exp,LES_10,validLES,lesBlockCenterRelSec,manualLagSec,0,targetDurationSec);
tag = '1h_mean';
titleStr = sprintf('%s, 1h mean from valid LES sets',caseTitle);
metricsRows = plotEightProfilesCorr( ...
    tag,titleStr,profileDir,metricsRows, ...
    z_exp,OBS_1h, ...
    x,WRF_1h, ...
    LES_1h.z,LES_1h, ...
    LES_CORR_1h.z,LES_CORR_1h, ...
    z_obj,u_obj,I_obj,cap);

writeMetricsCSV(fullfile(metricDir,'profile_metrics.csv'),headers,metricsRows);
writeMetricComparisonCSV(fullfile(metricDir,'profile_metrics_before_after.csv'),metricsRows);
writeMetricComparisonCSV(fullfile(metricDir,'time_series_metrics_before_after.csv'),tsMetricsRows);

% --------------------- plot profile before/after metrics by profile group --
% These figures use the same metricsRows data that are written to
% profile_metrics_before_after.csv. The x-axis is the 10-min profile block
% or the 1-hour mean profile, because profile metrics are already calculated
% across the observation heights.
profileMetricFigDir = fullfile(metricDir,'profile_before_after_figures');
makeDir(profileMetricFigDir);
plotProfileBeforeAfterByGroup(profileMetricFigDir,metricsRows);

% --------------------- plot time-series before/after metrics by height ----
% These figures use the same tsMetricsRows data that are written to
% time_series_metrics_before_after.csv. They show whether the lag correction
% improves MAE, RMSE, and R at each height.
tsMetricFigDir = fullfile(metricDir,'time_series_before_after_figures');
makeDir(tsMetricFigDir);
plotTimeSeriesBeforeAfterByHeight(tsMetricFigDir,tsMetricsRows,z_exp);

% --------------------- diagnostic: 100 m TKE and component ratios ----------
% Diagnose the 1h-mean profile at 100 m:
%   LES/DDES / OBS, LES/DDES shifted / OBS,
%   LES/DDES / WRF, LES/DDES shifted / WRF.
% Besides TKE, the same ratios are also calculated for u, v, and w.
% Note: LES/DDES U/V/W below are from the set profile files
%       sets/<setId>/radir_U_UMean.csv, e.g. 4190/4790/...,
%       not from the instantaneous RADIR*.csv time-series files.
diagHeight = 100;
diagNote = 'LES/DDES profile values are read from sets/<setId>/radir_U_UMean.csv and radir_RMean_uuMean_uuRTotal.csv; they are not read from RADIR*.csv.';

diagRows = calcTKERatioDiagnostic(diagHeight,z_exp,OBS_1h,x,WRF_1h,LES_1h,LES_CORR_1h);
writeDiagnosticCSV(fullfile(metricDir,'diagnostic_TKE_ratio_100m.csv'),diagRows);
writeDiagnosticTXT(fullfile(metricDir,'diagnostic_TKE_ratio_100m.txt'),diagRows,diagNote);
printTKERatioDiagnostic(diagRows);

uvwDiagRows = calcUVWRatioDiagnostic(diagHeight,z_exp,OBS_1h,x,WRF_1h,LES_1h,LES_CORR_1h);
writeDiagnosticCSV(fullfile(metricDir,'diagnostic_UVW_ratio_100m.csv'),uvwDiagRows);
writeDiagnosticTXT(fullfile(metricDir,'diagnostic_UVW_ratio_100m.txt'),uvwDiagRows,diagNote);
writeCombinedDiagnosticTXT(fullfile(metricDir,'diagnostic_TKE_UVW_ratio_100m.txt'),diagRows,uvwDiagRows,diagNote);
printUVWRatioDiagnostic(uvwDiagRows);


writeMetricsCSV(fullfile(metricDir,'time_series_metrics.csv'),headers,tsMetricsRows);
writeMetricsCSV(fullfile(metricDir,'lag_summary.csv'),lagHeaders,lagRows);

fprintf('\nDone. Figures, metrics, and lag summary are saved in:\n%s\n',outDir);

end

%% ========================================================================
%% subfunctions
%% ========================================================================

function makeDir(d)
    if ~exist(d,'dir')
        mkdir(d);
    end
end

function blocks = makeBlocks(idxAll,nBlock)
    idxAll = idxAll(:)';
    N = length(idxAll);
    step = floor(N/nBlock);
    blocks = cell(1,nBlock);
    for k = 1:nBlock
        if k < nBlock
            blocks{k} = idxAll((k-1)*step+1:k*step);
        else
            blocks{k} = idxAll((k-1)*step+1:end);
        end
    end
end

function OBS = calcObsProfile(ws,wd,ux,uy,uz,idx,useW)
    OBS.U = mean(ux(idx,:),1);
    OBS.V = mean(uy(idx,:),1);
    OBS.W = mean(uz(idx,:),1);

    OBS.WS = mean(ws(idx,:),1);
    OBS.WSstd = std(ws(idx,:),1);

    OBS.WD = meanDirection(wd(idx,:),1);
    OBS.WDstd = circStdDeg(wd(idx,:),1);

    sigU = std(ux(idx,:),1);
    sigV = std(uy(idx,:),1);
    sigW = std(uz(idx,:),1);

    OBS.TI_mag = OBS.WSstd ./ OBS.WS;
    OBS.TI_comp = sqrt(1/3*((sigU./OBS.WS).^2 + (sigV./OBS.WS).^2 + (sigW./OBS.WS).^2));

    if useW
        OBS.TKE = 0.5*(sigU.^2 + sigV.^2 + sigW.^2);
    else
        OBS.TKE = 0.5*(sigU.^2 + sigV.^2);
    end

    uwin = ux(idx,:);
    vwin = uy(idx,:);
    wwin = uz(idx,:);
    ufluc = bsxfun(@minus,uwin,mean(uwin,1));
    vfluc = bsxfun(@minus,vwin,mean(vwin,1));
    wfluc = bsxfun(@minus,wwin,mean(wwin,1));
    if useW
        TKE_inst = 0.5*(ufluc.^2 + vfluc.^2 + wfluc.^2);
    else
        TKE_inst = 0.5*(ufluc.^2 + vfluc.^2);
    end
    OBS.TKEstd = std(TKE_inst,1);
end

function mdir = meanDirection(dirDeg,dim)
    if nargin < 2
        dim = 1;
    end
    s = meanOmitNaN(sind(dirDeg),dim);
    c = meanOmitNaN(cosd(dirDeg),dim);
    mdir = mod(atan2d(s,c),360);
end

function sdeg = circStdDeg(dirDeg,dim)
    if nargin < 2
        dim = 1;
    end
    s = meanOmitNaN(sind(dirDeg),dim);
    c = meanOmitNaN(cosd(dirDeg),dim);
    R = sqrt(s.^2 + c.^2);
    R(R<=0) = NaN;
    sdeg = sqrt(-2*log(R))*180/pi;
end

function y = meanOmitNaN(x,dim)
    if nargin < 2
        dim = 1;
    end
    valid = ~isnan(x);
    x(~valid) = 0;
    count = sum(valid,dim);
    y = sum(x,dim) ./ count;
    y(count==0) = NaN;
end

function out = interpDirection(x,dirDeg,xq)
    ok = ~isnan(x) & ~isnan(dirDeg);
    if sum(ok) < 2
        out = nan(size(xq));
        return;
    end
    dirRad = unwrap(deg2rad(dirDeg(ok)));
    outRad = interp1(x(ok),dirRad,xq,'linear',NaN);
    out = mod(rad2deg(outRad),360);
end

function metricsRows = plotEightProfiles(tag,titleStr,profileDir,metricsRows,zObs,OBS,zWRF,WRF,zLES,LES,zFit,uFit,IFit,cap)

    % Interpolate model profiles to observation heights for profile metrics.
    WRF_WS_obs  = interp1(zWRF,WRF.WS,zObs,'linear',NaN);
    WRF_WD_obs  = interpDirection(zWRF,WRF.WD,zObs);
    WRF_TKE_obs = interp1(zWRF(1:length(WRF.TKE)),WRF.TKE,zObs,'linear',NaN);

    LES_WS_obs  = interp1(zLES,LES.WS,zObs,'linear',NaN);
    LES_WD_obs  = interpDirection(zLES,LES.WD,zObs);
    LES_TKE_obs = interp1(zLES,LES.TKE,zObs,'linear',NaN);
    LES_TI_obs  = interp1(zLES,LES.TI,zObs,'linear',NaN);

    % Metrics for the corresponding profile figures.
    metricsRows = addMetric(metricsRows,tag,'profile_WS','wind speed','WRF',WRF_WS_obs(:),OBS.WS(:),false);
    metricsRows = addMetric(metricsRows,tag,'profile_WS','wind speed','LES/DDES',LES_WS_obs(:),OBS.WS(:),false);
    metricsRows = addMetric(metricsRows,tag,'profile_TI','TI','LES/DDES',LES_TI_obs(:),OBS.TI_mag(:),false);
    metricsRows = addMetric(metricsRows,tag,'profile_WD','wind direction','WRF',WRF_WD_obs(:),OBS.WD(:),true);
    metricsRows = addMetric(metricsRows,tag,'profile_WD','wind direction','LES/DDES',LES_WD_obs(:),OBS.WD(:),true);
    metricsRows = addMetric(metricsRows,tag,'profile_TKE','TKE','WRF',WRF_TKE_obs(:),OBS.TKE(:),false);
    metricsRows = addMetric(metricsRows,tag,'profile_TKE','TKE','LES/DDES',LES_TKE_obs(:),OBS.TKE(:),false);

    % ---------- figure 1: wind speed, 0-2000 m ----------
    figure('Visible','off');
    hObs = plot(OBS.WS,zObs,'ok'); hold on;
    hErr = drawHorizontalErrorBars(OBS.WS,zObs,OBS.WSstd,cap,'k-');
    hFit = plot(uFit,zFit,'-b');
    hWRF = plot(WRF.WS,zWRF,'-g');
    hLES = plot(LES.WS,zLES,'-r');
    xlabel('wind speed (m/s)'); ylabel('Height (m)');
    title(['wind speed, ' titleStr]);
    legend([hObs hErr hFit hWRF hLES],{'OBS avg','OBS std','fit','WRF','LES/DDES'},'Location','best');
    axis([0 30 0 2000]); grid on;
    saveCurrentFigure(profileDir,[tag '_01_WS_0_2000']);

    % ---------- figure 2: wind speed, 0-250 m ----------
    figure('Visible','off');
    hObs = plot(OBS.WS,zObs,'ok'); hold on;
    hErr = drawHorizontalErrorBars(OBS.WS,zObs,OBS.WSstd,cap,'k-');
    hFit = plot(uFit,zFit,'-b');
    hWRF = plot(WRF.WS,zWRF,'-g');
    hLES = plot(LES.WS,zLES,'-r');
    xlabel('wind speed (m/s)'); ylabel('Height (m)');
    title(['wind speed, ' titleStr]);
    legend([hObs hErr hFit hWRF hLES],{'OBS avg','OBS std','fit','WRF','LES/DDES'},'Location','best');
    axis([0 30 0 250]); grid on;
    saveCurrentFigure(profileDir,[tag '_02_WS_0_250']);

    % ---------- figure 3: TI, 0-2000 m ----------
    figure('Visible','off');
    hLES = plot(LES.TI,zLES,'-r'); hold on;
    hObs = plot(OBS.TI_mag,zObs,'ok');
    hObs2 = plot(OBS.TI_comp,zObs,'-k');
    hFit = plot(IFit,zFit,'-b');
    xlabel('TI'); ylabel('Height (m)');
    title(['TI, ' titleStr]);
    legend([hLES hObs hObs2 hFit],{'LES/DDES','OBS std(Umag)/mean(Umag)','OBS component TI','fit'},'Location','best');
    axis([0 2 0 2000]); grid on;
    saveCurrentFigure(profileDir,[tag '_03_TI_0_2000']);

    % ---------- figure 4: TI, 0-250 m ----------
    figure('Visible','off');
    hLES = plot(LES.TI,zLES,'-r'); hold on;
    hObs = plot(OBS.TI_mag,zObs,'ok');
    hObs2 = plot(OBS.TI_comp,zObs,'-k');
    hFit = plot(IFit,zFit,'-b');
    xlabel('TI'); ylabel('Height (m)');
    title(['TI, ' titleStr]);
    legend([hLES hObs hObs2 hFit],{'LES/DDES','OBS std(Umag)/mean(Umag)','OBS component TI','fit'},'Location','best');
    axis([0 2 0 250]); grid on;
    saveCurrentFigure(profileDir,[tag '_04_TI_0_250']);

    % ---------- figure 5: wind direction, 0-2000 m ----------
    figure('Visible','off');
    hWRF = plot(WRF.WD,zWRF,'-g'); hold on;
    hLES = plot(LES.WD,zLES,'-r');
    hObs = plot(OBS.WD,zObs,'ok');
    hErr = drawHorizontalErrorBars(OBS.WD,zObs,OBS.WDstd,cap,'k-');
    xlabel('wind direction (deg)'); ylabel('Height (m)');
    title(['wind direction, ' titleStr]);
    legend([hWRF hLES hObs hErr],{'WRF','LES/DDES','OBS avg','OBS circ std'},'Location','best');
    axis([0 360 0 2000]); grid on;
    saveCurrentFigure(profileDir,[tag '_05_WD_0_2000']);

    % ---------- figure 6: TKE, 0-2000 m ----------
    figure('Visible','off');
    hLES = plot(LES.TKE,zLES,'-r'); hold on;
    hObs = plot(OBS.TKE,zObs,'ok');
    hErr = drawHorizontalErrorBars(OBS.TKE,zObs,OBS.TKEstd,cap,'k-');
    hWRF = plot(WRF.TKE,zWRF(1:length(WRF.TKE)),'-g');
    xlabel('TKE (m^2/s^2)'); ylabel('Height (m)');
    title(['TKE, ' titleStr]);
    legend([hLES hObs hErr hWRF],{'LES/DDES','OBS','OBS std','WRF'},'Location','best');
    axis([0 10 0 2000]); grid on;
    saveCurrentFigure(profileDir,[tag '_06_TKE_0_2000']);

    % ---------- figure 7: TKE, 0-250 m ----------
    figure('Visible','off');
    hLES = plot(LES.TKE,zLES,'-r'); hold on;
    hObs = plot(OBS.TKE,zObs,'ok');
    hErr = drawHorizontalErrorBars(OBS.TKE,zObs,OBS.TKEstd,cap,'k-');
    hWRF = plot(WRF.TKE,zWRF(1:length(WRF.TKE)),'-g');
    xlabel('TKE (m^2/s^2)'); ylabel('Height (m)');
    title(['TKE, ' titleStr]);
    legend([hLES hObs hErr hWRF],{'LES/DDES','OBS','OBS std','WRF'},'Location','best');
    axis([0 10 0 250]); grid on;
    saveCurrentFigure(profileDir,[tag '_07_TKE_0_250']);

    % ---------- figure 8: wind direction, 0-250 m ----------
    figure('Visible','off');
    hWRF = plot(WRF.WD,zWRF,'-g'); hold on;
    hLES = plot(LES.WD,zLES,'-r');
    hObs = plot(OBS.WD,zObs,'ok');
    hErr = drawHorizontalErrorBars(OBS.WD,zObs,OBS.WDstd,cap,'k-');
    xlabel('wind direction (deg)'); ylabel('Height (m)');
    title(['wind direction, ' titleStr]);
    legend([hWRF hLES hObs hErr],{'WRF','LES/DDES','OBS avg','OBS circ std'},'Location','best');
    axis([0 360 0 250]); grid on;
    saveCurrentFigure(profileDir,[tag '_08_WD_0_250']);
end



function CORR = buildCorrectedLESProfileFromSets(zObs,LES_10,validLES,lesBlockCenterRelSec,lagSec,edgeStart,edgeEnd)
    % Corrected profile after shifting LES/DDES earlier by lagSec.
    % All LES variables in the corrected profile are based on the 10-min set
    % profiles. TKE is therefore from radir_RMean_uuMean_uuRTotal.csv.
    shiftedCenter = lesBlockCenterRelSec(:) - lagSec;
    idx = validLES(:) & shiftedCenter >= edgeStart & shiftedCenter <= edgeEnd;

    nz = length(zObs);
    CORR.z = zObs(:);
    CORR.u = nan(nz,1);
    CORR.v = nan(nz,1);
    CORR.w = nan(nz,1);
    CORR.WS = nan(nz,1);
    CORR.WD = nan(nz,1);
    CORR.TI = nan(nz,1);
    CORR.TKE = nan(nz,1);

    if sum(idx) < 1
        return;
    end

    useIdx = find(idx);
    Umat = nan(nz,length(useIdx));
    Vmat = nan(nz,length(useIdx));
    Wmat = nan(nz,length(useIdx));
    WSmat = nan(nz,length(useIdx));
    WDmat = nan(nz,length(useIdx));
    TImat = nan(nz,length(useIdx));
    TKEmat = nan(nz,length(useIdx));

    for kk = 1:length(useIdx)
        ip = useIdx(kk);
        Umat(:,kk) = interp1(LES_10(ip).z,LES_10(ip).u,zObs,'linear',NaN)';
        Vmat(:,kk) = interp1(LES_10(ip).z,LES_10(ip).v,zObs,'linear',NaN)';
        Wmat(:,kk) = interp1(LES_10(ip).z,LES_10(ip).w,zObs,'linear',NaN)';
        WSmat(:,kk) = interp1(LES_10(ip).z,LES_10(ip).WS,zObs,'linear',NaN)';
        WDmat(:,kk) = interpDirection(LES_10(ip).z,LES_10(ip).WD,zObs)';
        TImat(:,kk) = interp1(LES_10(ip).z,LES_10(ip).TI,zObs,'linear',NaN)';
        TKEmat(:,kk) = interp1(LES_10(ip).z,LES_10(ip).TKE,zObs,'linear',NaN)';
    end

    CORR.u = meanOmitNaN(Umat,2);
    CORR.v = meanOmitNaN(Vmat,2);
    CORR.w = meanOmitNaN(Wmat,2);
    CORR.WS = meanOmitNaN(WSmat,2);
    CORR.WD = meanDirection(WDmat,2);
    CORR.TI = meanOmitNaN(TImat,2);
    CORR.TKE = meanOmitNaN(TKEmat,2);
end

function metricsRows = plotEightProfilesCorr(tag,titleStr,profileDir,metricsRows,zObs,OBS,zWRF,WRF,zLES,LES,zCorr,CORR,zFit,uFit,IFit,cap)

    % Interpolate model profiles to observation heights for profile metrics.
    WRF_WS_obs  = interp1(zWRF,WRF.WS,zObs,'linear',NaN);
    WRF_WD_obs  = interpDirection(zWRF,WRF.WD,zObs);
    WRF_TKE_obs = interp1(zWRF(1:length(WRF.TKE)),WRF.TKE,zObs,'linear',NaN);

    LES_WS_obs  = interp1(zLES,LES.WS,zObs,'linear',NaN);
    LES_WD_obs  = interpDirection(zLES,LES.WD,zObs);
    LES_TKE_obs = interp1(zLES,LES.TKE,zObs,'linear',NaN);
    LES_TI_obs  = interp1(zLES,LES.TI,zObs,'linear',NaN);

    % Metrics before and after lag correction.
    metricsRows = addMetric(metricsRows,tag,'profile_WS','wind speed','WRF',WRF_WS_obs(:),OBS.WS(:),false);
    metricsRows = addMetric(metricsRows,tag,'profile_WS','wind speed','LES/DDES',LES_WS_obs(:),OBS.WS(:),false);
    metricsRows = addMetric(metricsRows,tag,'profile_WS','wind speed','LES/DDES lag-corrected',CORR.WS(:),OBS.WS(:),false);
    metricsRows = addMetric(metricsRows,tag,'profile_TI','TI','LES/DDES',LES_TI_obs(:),OBS.TI_mag(:),false);
    metricsRows = addMetric(metricsRows,tag,'profile_TI','TI','LES/DDES lag-corrected',CORR.TI(:),OBS.TI_mag(:),false);
    metricsRows = addMetric(metricsRows,tag,'profile_WD','wind direction','WRF',WRF_WD_obs(:),OBS.WD(:),true);
    metricsRows = addMetric(metricsRows,tag,'profile_WD','wind direction','LES/DDES',LES_WD_obs(:),OBS.WD(:),true);
    metricsRows = addMetric(metricsRows,tag,'profile_WD','wind direction','LES/DDES lag-corrected',CORR.WD(:),OBS.WD(:),true);
    metricsRows = addMetric(metricsRows,tag,'profile_TKE','TKE','WRF',WRF_TKE_obs(:),OBS.TKE(:),false);
    metricsRows = addMetric(metricsRows,tag,'profile_TKE','TKE','LES/DDES',LES_TKE_obs(:),OBS.TKE(:),false);
    metricsRows = addMetric(metricsRows,tag,'profile_TKE','TKE','LES/DDES lag-corrected',CORR.TKE(:),OBS.TKE(:),false);

    % ---------- figure 1: wind speed, 0-2000 m ----------
    figure('Visible','off');
    hObs = plot(OBS.WS,zObs,'ok'); hold on;
    hErr = drawHorizontalErrorBars(OBS.WS,zObs,OBS.WSstd,cap,'k-');
    hFit = plot(uFit,zFit,'-b');
    hWRF = plot(WRF.WS,zWRF,'-g');
    hLES = plot(LES.WS,zLES,'-r');
    hCorr = plot(CORR.WS,zCorr,'m--s');
    xlabel('wind speed (m/s)'); ylabel('Height (m)');
    title(['wind speed, ' titleStr]);
    legend([hObs hErr hFit hWRF hLES hCorr],{'OBS avg','OBS std','fit','WRF','LES/DDES','LES/DDES shifted'},'Location','best');
    axis([0 30 0 2000]); grid on;
    saveCurrentFigure(profileDir,[tag '_01_WS_0_2000']);

    % ---------- figure 2: wind speed, 0-250 m ----------
    figure('Visible','off');
    hObs = plot(OBS.WS,zObs,'ok'); hold on;
    hErr = drawHorizontalErrorBars(OBS.WS,zObs,OBS.WSstd,cap,'k-');
    hFit = plot(uFit,zFit,'-b');
    hWRF = plot(WRF.WS,zWRF,'-g');
    hLES = plot(LES.WS,zLES,'-r');
    hCorr = plot(CORR.WS,zCorr,'m--s');
    xlabel('wind speed (m/s)'); ylabel('Height (m)');
    title(['wind speed, ' titleStr]);
    legend([hObs hErr hFit hWRF hLES hCorr],{'OBS avg','OBS std','fit','WRF','LES/DDES','LES/DDES shifted'},'Location','best');
    axis([0 30 0 250]); grid on;
    saveCurrentFigure(profileDir,[tag '_02_WS_0_250']);

    % ---------- figure 3: TI, 0-2000 m ----------
    figure('Visible','off');
    hLES = plot(LES.TI,zLES,'-r'); hold on;
    hCorr = plot(CORR.TI,zCorr,'m--s');
    hObs = plot(OBS.TI_mag,zObs,'ok');
    hObs2 = plot(OBS.TI_comp,zObs,'-k');
    hFit = plot(IFit,zFit,'-b');
    xlabel('TI'); ylabel('Height (m)');
    title(['TI, ' titleStr]);
    legend([hLES hCorr hObs hObs2 hFit],{'LES/DDES','LES/DDES shifted','OBS std(Umag)/mean(Umag)','OBS component TI','fit'},'Location','best');
    axis([0 2 0 2000]); grid on;
    saveCurrentFigure(profileDir,[tag '_03_TI_0_2000']);

    % ---------- figure 4: TI, 0-250 m ----------
    figure('Visible','off');
    hLES = plot(LES.TI,zLES,'-r'); hold on;
    hCorr = plot(CORR.TI,zCorr,'m--s');
    hObs = plot(OBS.TI_mag,zObs,'ok');
    hObs2 = plot(OBS.TI_comp,zObs,'-k');
    hFit = plot(IFit,zFit,'-b');
    xlabel('TI'); ylabel('Height (m)');
    title(['TI, ' titleStr]);
    legend([hLES hCorr hObs hObs2 hFit],{'LES/DDES','LES/DDES shifted','OBS std(Umag)/mean(Umag)','OBS component TI','fit'},'Location','best');
    axis([0 2 0 250]); grid on;
    saveCurrentFigure(profileDir,[tag '_04_TI_0_250']);

    % ---------- figure 5: wind direction, 0-2000 m ----------
    figure('Visible','off');
    hWRF = plot(WRF.WD,zWRF,'-g'); hold on;
    hLES = plot(LES.WD,zLES,'-r');
    hCorr = plot(CORR.WD,zCorr,'m--s');
    hObs = plot(OBS.WD,zObs,'ok');
    hErr = drawHorizontalErrorBars(OBS.WD,zObs,OBS.WDstd,cap,'k-');
    xlabel('wind direction (deg)'); ylabel('Height (m)');
    title(['wind direction, ' titleStr]);
    legend([hWRF hLES hCorr hObs hErr],{'WRF','LES/DDES','LES/DDES shifted','OBS avg','OBS circ std'},'Location','best');
    axis([0 360 0 2000]); grid on;
    saveCurrentFigure(profileDir,[tag '_05_WD_0_2000']);

    % ---------- figure 6: TKE, 0-2000 m ----------
    figure('Visible','off');
    hLES = plot(LES.TKE,zLES,'-r'); hold on;
    hCorr = plot(CORR.TKE,zCorr,'m--s');
    hObs = plot(OBS.TKE,zObs,'ok');
    hErr = drawHorizontalErrorBars(OBS.TKE,zObs,OBS.TKEstd,cap,'k-');
    hWRF = plot(WRF.TKE,zWRF(1:length(WRF.TKE)),'-g');
    xlabel('TKE (m^2/s^2)'); ylabel('Height (m)');
    title(['TKE, ' titleStr]);
    legend([hLES hCorr hObs hErr hWRF],{'LES/DDES','LES/DDES shifted','OBS','OBS std','WRF'},'Location','best');
    axis([0 10 0 2000]); grid on;
    saveCurrentFigure(profileDir,[tag '_06_TKE_0_2000']);

    % ---------- figure 7: TKE, 0-250 m ----------
    figure('Visible','off');
    hLES = plot(LES.TKE,zLES,'-r'); hold on;
    hCorr = plot(CORR.TKE,zCorr,'m--s');
    hObs = plot(OBS.TKE,zObs,'ok');
    hErr = drawHorizontalErrorBars(OBS.TKE,zObs,OBS.TKEstd,cap,'k-');
    hWRF = plot(WRF.TKE,zWRF(1:length(WRF.TKE)),'-g');
    xlabel('TKE (m^2/s^2)'); ylabel('Height (m)');
    title(['TKE, ' titleStr]);
    legend([hLES hCorr hObs hErr hWRF],{'LES/DDES','LES/DDES shifted','OBS','OBS std','WRF'},'Location','best');
    axis([0 10 0 250]); grid on;
    saveCurrentFigure(profileDir,[tag '_07_TKE_0_250']);

    % ---------- figure 8: wind direction, 0-250 m ----------
    figure('Visible','off');
    hWRF = plot(WRF.WD,zWRF,'-g'); hold on;
    hLES = plot(LES.WD,zLES,'-r');
    hCorr = plot(CORR.WD,zCorr,'m--s');
    hObs = plot(OBS.WD,zObs,'ok');
    hErr = drawHorizontalErrorBars(OBS.WD,zObs,OBS.WDstd,cap,'k-');
    xlabel('wind direction (deg)'); ylabel('Height (m)');
    title(['wind direction, ' titleStr]);
    legend([hWRF hLES hCorr hObs hErr],{'WRF','LES/DDES','LES/DDES shifted','OBS avg','OBS circ std'},'Location','best');
    axis([0 360 0 250]); grid on;
    saveCurrentFigure(profileDir,[tag '_08_WD_0_250']);
end

function hErr = drawHorizontalErrorBars(x,y,err,cap,lineSpec)
    hErr = plot(nan,nan,lineSpec);
    for ii = 1:length(y)
        if isnan(x(ii)) || isnan(err(ii))
            continue;
        end
        xL = x(ii) - err(ii);
        xR = x(ii) + err(ii);
        plot([xL xR],[y(ii) y(ii)],lineSpec,'HandleVisibility','off');
        plot([xL xL],[y(ii)-cap/2 y(ii)+cap/2],lineSpec,'HandleVisibility','off');
        plot([xR xR],[y(ii)-cap/2 y(ii)+cap/2],lineSpec,'HandleVisibility','off');
    end
end

function saveCurrentFigure(folder,nameBase)
    saveas(gcf,fullfile(folder,[nameBase '.png']));
    saveas(gcf,fullfile(folder,[nameBase '.fig']));
    close(gcf);
end

function rows = addMetric(rows,groupName,figName,varName,modelName,pred,obs,isDir)
    pred = pred(:);
    obs = obs(:);
    ok = ~isnan(pred) & ~isnan(obs);
    pred = pred(ok);
    obs = obs(ok);
    N = length(obs);

    if N == 0
        MAE = NaN; MBE = NaN; RMSE = NaN; R = NaN; R2 = NaN;
    else
        if isDir
            e = angleDiffDeg(pred,obs);
            MAE = mean(abs(e));
            MBE = mean(e);
            RMSE = sqrt(mean(e.^2));
            R = mean(cosd(e));  % circular agreement index for wind direction
            R2 = R^2;
        else
            e = pred - obs;
            MAE = mean(abs(e));
            MBE = mean(e);
            RMSE = sqrt(mean(e.^2));
            if N >= 2 && std(pred) > 0 && std(obs) > 0
                C = corrcoef(pred,obs);
                R = C(1,2);
            else
                R = NaN;
            end
            R2 = R^2;
        end
    end

    rows(end+1,:) = {groupName,figName,varName,modelName,MAE,MBE,RMSE,R,R2,N};
end

function d = angleDiffDeg(pred,obs)
    d = mod(pred - obs + 180,360) - 180;
end

function [tBlock,TKEblk] = blockTKEFromComponents(t,Ux,Uy,Uz,timeRange,useW)
    edges = linspace(timeRange(1),timeRange(2),7) - timeRange(1);
    tBlock = zeros(6,1);
    TKEblk = nan(6,1);
    for k = 1:6
        if k < 6
            idx = t >= edges(k) & t < edges(k+1);
        else
            idx = t >= edges(k) & t <= edges(k+1);
        end
        tBlock(k) = (edges(k)+edges(k+1))/2;
        if sum(idx) < 2
            continue;
        end
        sigU = std(Ux(idx),1);
        sigV = std(Uy(idx),1);
        sigW = std(Uz(idx),1);
        if useW
            TKEblk(k) = 0.5*(sigU^2 + sigV^2 + sigW^2);
        else
            TKEblk(k) = 0.5*(sigU^2 + sigV^2);
        end
    end
end

function [tBlock,TKEblk] = blockTKEFromObs(obsBlocks,Ux,Uy,Uz,useW)
    tBlock = ((1:6)' - 0.5) * 600;
    TKEblk = nan(6,1);
    for k = 1:6
        idx = obsBlocks{k};
        sigU = std(Ux(idx),1);
        sigV = std(Uy(idx),1);
        sigW = std(Uz(idx),1);
        if useW
            TKEblk(k) = 0.5*(sigU^2 + sigV^2 + sigW^2);
        else
            TKEblk(k) = 0.5*(sigU^2 + sigV^2);
        end
    end
end


function out = estimateLagScanRobust(tModel,model,tObs,obs,lagRange,lagStep,smoothWindowSec,minOverlapRatio)
    lags = lagRange(1):lagStep:lagRange(2);
    scores = nan(size(lags));
    rmses = nan(size(lags));
    Ns = zeros(size(lags));

    totalN = length(tObs);
    minN = max(10,round(totalN*minOverlapRatio));

    for ii = 1:length(lags)
        lag = lags(ii);

        % Positive lag means model/LES is delayed, so shift LES earlier.
        predRaw = interp1(tModel-lag,model,tObs,'linear',NaN);
        okRaw = ~isnan(predRaw) & ~isnan(obs);
        Ns(ii) = sum(okRaw);
        if Ns(ii) < minN
            continue;
        end

        p = predRaw(okRaw);
        o = obs(okRaw);

        % Use anomaly correlation for lag search, not raw-value correlation.
        % This reduces the effect of mean bias and different amplitude.
        p2 = preprocessForLag(p,smoothWindowSec);
        o2 = preprocessForLag(o,smoothWindowSec);
        ok = ~isnan(p2) & ~isnan(o2);
        if sum(ok) < minN
            continue;
        end

        if std(p2(ok)) > 0 && std(o2(ok)) > 0
            C = corrcoef(p2(ok),o2(ok));
            scores(ii) = C(1,2);
        end

        % RMSE is still calculated using raw values after the same shift.
        rmses(ii) = sqrt(mean((p-o).^2));
    end

    % Main criterion: largest anomaly correlation.
    % Tie-breaker: smaller raw RMSE.
    bestScore = -Inf;
    bestLag = 0;
    bestRMSE = NaN;
    bestN = 0;

    for ii = 1:length(lags)
        if isnan(scores(ii))
            continue;
        end
        if scores(ii) > bestScore || (abs(scores(ii)-bestScore) < 1e-6 && rmses(ii) < bestRMSE)
            bestScore = scores(ii);
            bestLag = lags(ii);
            bestRMSE = rmses(ii);
            bestN = Ns(ii);
        end
    end

    out.lagSec = bestLag;
    out.score = bestScore;
    out.rmse = bestRMSE;
    out.N = bestN;
    out.lags = lags;
    out.scores = scores;
    out.rmses = rmses;
end

function y2 = preprocessForLag(y,smoothWindowSec)
    y = y(:);
    % Fill isolated NaNs by linear interpolation when possible.
    t = (1:length(y))';
    ok = ~isnan(y);
    if sum(ok) < 2
        y2 = nan(size(y));
        return;
    end
    y(~ok) = interp1(t(ok),y(ok),t(~ok),'linear','extrap');

    % Light smoothing to reduce very high-frequency mismatch.
    win = max(1,round(smoothWindowSec));
    ySmooth = runningMeanSimple(y,win);

    % Use fluctuation anomaly and standardize amplitude.
    y2 = ySmooth - mean(ySmooth);
    sy = std(y2);
    if sy > 0
        y2 = y2 ./ sy;
    else
        y2(:) = NaN;
    end
end

function ymean = runningMeanSimple(y,win)
    if win <= 1
        ymean = y;
        return;
    end
    kernel = ones(win,1);
    valid = ~isnan(y);
    y0 = y;
    y0(~valid) = 0;
    num = conv(y0,kernel,'same');
    den = conv(double(valid),kernel,'same');
    ymean = num ./ den;
    ymean(den==0) = NaN;
end


function writeMetricComparisonCSV(filename,rows)
    headers = {'Group','Figure','Variable','Metric','Before','After','AfterMinusBefore','ImprovementPercent'};
    out = {};
    keys = {};
    for i = 1:size(rows,1)
        model = rows{i,4};
        if strcmp(model,'LES/DDES')
            key = [rows{i,1} '|' rows{i,2} '|' rows{i,3}];
            keys{end+1} = key;
        end
    end

    for ik = 1:length(keys)
        parts = splitString(keys{ik},'|');
        g = parts{1}; f = parts{2}; vname = parts{3};
        ib = findMetricRow(rows,g,f,vname,'LES/DDES');
        ia = findMetricRow(rows,g,f,vname,'LES/DDES lag-corrected');
        if ib < 1 || ia < 1
            continue;
        end
        metricNames = {'MAE','MBE','RMSE','R','R2'};
        for m = 1:length(metricNames)
            before = rows{ib,4+m};
            after = rows{ia,4+m};
            delta = after - before;
            if strcmp(metricNames{m},'MAE') || strcmp(metricNames{m},'RMSE')
                if abs(before) > 0
                    imp = (before - after)/abs(before)*100;
                else
                    imp = NaN;
                end
            elseif strcmp(metricNames{m},'MBE')
                if abs(before) > 0
                    imp = (abs(before) - abs(after))/abs(before)*100;
                else
                    imp = NaN;
                end
            else
                imp = delta;
            end
            out(end+1,:) = {g,f,vname,metricNames{m},before,after,delta,imp};
        end
    end
    writeMetricsCSV(filename,headers,out);
end

function idx = findMetricRow(rows,g,f,vname,model)
    idx = -1;
    for i = 1:size(rows,1)
        if strcmp(rows{i,1},g) && strcmp(rows{i,2},f) && strcmp(rows{i,3},vname) && strcmp(rows{i,4},model)
            idx = i;
            return;
        end
    end
end


function plotProfileBeforeAfterByGroup(outFolder,rows)
    % Profile-level comparison of LES/DDES metrics before and after lag correction.
    % This function uses metricsRows directly.
    % rows columns:
    % {'Group','Figure','Variable','Model','MAE','MBE','RMSE','R','R2','N'}
    %
    % Note:
    % Profile metrics are not height-wise metrics. Each value is calculated
    % across all observation heights used in one profile figure. Therefore,
    % the x-axis here is the profile group: 10-min block or 1h mean.

    figNames = {'profile_WS','profile_TI','profile_WD','profile_TKE'};
    variables = {'wind speed','TI','wind direction','TKE'};
    varTags = {'profile_wind_speed','profile_TI','profile_wind_direction','profile_TKE'};
    yLabelsMAE  = {'MAE (m/s)','MAE','MAE (deg)','MAE (m^2/s^2)'};
    yLabelsRMSE = {'RMSE (m/s)','RMSE','RMSE (deg)','RMSE (m^2/s^2)'};

    for iv = 1:length(variables)

        figName = figNames{iv};
        vname = variables{iv};

        groups = collectMetricGroups(rows,figName,vname);
        if isempty(groups)
            continue;
        end

        nGroup = length(groups);
        x = 1:nGroup;
        labels = cell(1,nGroup);

        maeBefore  = nan(1,nGroup);
        maeAfter   = nan(1,nGroup);
        rmseBefore = nan(1,nGroup);
        rmseAfter  = nan(1,nGroup);
        rBefore    = nan(1,nGroup);
        rAfter     = nan(1,nGroup);

        for ig = 1:nGroup
            groupName = groups{ig};
            labels{ig} = shortProfileGroupLabel(groupName);

            ib = findMetricRow(rows,groupName,figName,vname,'LES/DDES');
            ia = findMetricRow(rows,groupName,figName,vname,'LES/DDES lag-corrected');

            if ib < 1 || ia < 1
                continue;
            end

            maeBefore(ig)  = rows{ib,5};
            maeAfter(ig)   = rows{ia,5};
            rmseBefore(ig) = rows{ib,7};
            rmseAfter(ig)  = rows{ia,7};
            rBefore(ig)    = rows{ib,8};
            rAfter(ig)     = rows{ia,8};
        end

        maeImp = safeImprovementPercent(maeBefore,maeAfter);
        rmseImp = safeImprovementPercent(rmseBefore,rmseAfter);
        rDelta = rAfter - rBefore;

        % Main comparison figure: before/after error and improvement by profile group.
        figure('Visible','off','Position',[100 100 1250 850]);

        subplot(2,2,1);
        plot(x,maeBefore,'ro-','LineWidth',1.2); hold on;
        plot(x,maeAfter,'mo--','LineWidth',1.2);
        set(gca,'XTick',x,'XTickLabel',labels);
        xlabel('Profile group');
        ylabel(yLabelsMAE{iv});
        title([vname ' profile MAE before/after lag correction']);
        legend('Before','After','Location','best');
        grid on;

        subplot(2,2,2);
        plot(x,rmseBefore,'ro-','LineWidth',1.2); hold on;
        plot(x,rmseAfter,'mo--','LineWidth',1.2);
        set(gca,'XTick',x,'XTickLabel',labels);
        xlabel('Profile group');
        ylabel(yLabelsRMSE{iv});
        title([vname ' profile RMSE before/after lag correction']);
        legend('Before','After','Location','best');
        grid on;

        subplot(2,2,3);
        bar(x,maeImp);
        set(gca,'XTick',x,'XTickLabel',labels);
        xlabel('Profile group');
        ylabel('MAE improvement (%)');
        title('Positive means MAE is reduced');
        grid on;

        subplot(2,2,4);
        bar(x,rmseImp);
        set(gca,'XTick',x,'XTickLabel',labels);
        xlabel('Profile group');
        ylabel('RMSE improvement (%)');
        title('Positive means RMSE is reduced');
        grid on;

        saveas(gcf,fullfile(outFolder,[varTags{iv} '_before_after_by_profile_group.png']));
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_before_after_by_profile_group.fig']));
        close(gcf);

        % R comparison figure.
        figure('Visible','off','Position',[100 100 950 500]);
        plot(x,rBefore,'ro-','LineWidth',1.2); hold on;
        plot(x,rAfter,'mo--','LineWidth',1.2);
        set(gca,'XTick',x,'XTickLabel',labels);
        xlabel('Profile group');
        ylabel('R or circular agreement');
        title([vname ' profile R before/after lag correction']);
        legend('Before','After','Location','best');
        grid on;

        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_before_after_by_profile_group.png']));
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_before_after_by_profile_group.fig']));
        close(gcf);

        % R change figure.
        figure('Visible','off','Position',[100 100 950 500]);
        bar(x,rDelta);
        set(gca,'XTick',x,'XTickLabel',labels);
        xlabel('Profile group');
        ylabel('After - Before');
        title([vname ' profile R change after lag correction']);
        grid on;

        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_change_by_profile_group.png']));
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_change_by_profile_group.fig']));
        close(gcf);
    end

    % One summary figure: mean improvement over all profile groups.
    plotProfileMeanImprovementSummary(outFolder,rows,figNames,variables);
end

function groups = collectMetricGroups(rows,figName,vname)
    groups = {};
    for i = 1:size(rows,1)
        if strcmp(rows{i,2},figName) && strcmp(rows{i,3},vname) && strcmp(rows{i,4},'LES/DDES')
            g = rows{i,1};
            if ~cellContainsString(groups,g)
                groups{end+1} = g;
            end
        end
    end
end

function tf = cellContainsString(c,str)
    tf = false;
    for i = 1:length(c)
        if strcmp(c{i},str)
            tf = true;
            return;
        end
    end
end

function label = shortProfileGroupLabel(groupName)
    % Convert long tags such as 10min_01_3600_4200s_set4100 to B1.
    % Keep 1h_mean as 1h.
    if strcmp(groupName,'1h_mean')
        label = '1h';
        return;
    end

    if length(groupName) >= 8 && strcmp(groupName(1:6),'10min_')
        label = ['B' groupName(7:8)];
    else
        label = groupName;
    end
end

function plotProfileMeanImprovementSummary(outFolder,rows,figNames,variables)
    nVar = length(variables);
    x = 1:nVar;
    labels = variables;
    meanMAEImp = nan(1,nVar);
    meanRMSEImp = nan(1,nVar);
    meanRDelta = nan(1,nVar);

    for iv = 1:nVar
        groups = collectMetricGroups(rows,figNames{iv},variables{iv});
        maeBefore = nan(1,length(groups));
        maeAfter = nan(1,length(groups));
        rmseBefore = nan(1,length(groups));
        rmseAfter = nan(1,length(groups));
        rBefore = nan(1,length(groups));
        rAfter = nan(1,length(groups));

        for ig = 1:length(groups)
            ib = findMetricRow(rows,groups{ig},figNames{iv},variables{iv},'LES/DDES');
            ia = findMetricRow(rows,groups{ig},figNames{iv},variables{iv},'LES/DDES lag-corrected');
            if ib < 1 || ia < 1
                continue;
            end
            maeBefore(ig) = rows{ib,5};
            maeAfter(ig) = rows{ia,5};
            rmseBefore(ig) = rows{ib,7};
            rmseAfter(ig) = rows{ia,7};
            rBefore(ig) = rows{ib,8};
            rAfter(ig) = rows{ia,8};
        end

        maeImp = safeImprovementPercent(maeBefore,maeAfter);
        rmseImp = safeImprovementPercent(rmseBefore,rmseAfter);
        meanMAEImp(iv) = meanOmitNaN(maeImp,2);
        meanRMSEImp(iv) = meanOmitNaN(rmseImp,2);
        meanRDelta(iv) = meanOmitNaN(rAfter-rBefore,2);
    end

    figure('Visible','off','Position',[100 100 1100 500]);
    bar(x-0.17,meanMAEImp,0.34); hold on;
    bar(x+0.17,meanRMSEImp,0.34);
    set(gca,'XTick',x,'XTickLabel',labels);
    xlabel('Profile variable');
    ylabel('Mean improvement (%)');
    title('Mean profile error improvement after lag correction');
    legend('MAE improvement','RMSE improvement','Location','best');
    grid on;
    saveas(gcf,fullfile(outFolder,'profile_mean_MAE_RMSE_improvement_summary.png'));
    saveas(gcf,fullfile(outFolder,'profile_mean_MAE_RMSE_improvement_summary.fig'));
    close(gcf);

    figure('Visible','off','Position',[100 100 1100 500]);
    bar(x,meanRDelta);
    set(gca,'XTick',x,'XTickLabel',labels);
    xlabel('Profile variable');
    ylabel('Mean R change, after - before');
    title('Mean profile R change after lag correction');
    grid on;
    saveas(gcf,fullfile(outFolder,'profile_mean_R_change_summary.png'));
    saveas(gcf,fullfile(outFolder,'profile_mean_R_change_summary.fig'));
    close(gcf);
end

function plotTimeSeriesBeforeAfterByHeight(outFolder,rows,z_exp)
    % Height-wise comparison of LES/DDES metrics before and after lag correction.
    % This function uses tsMetricsRows directly.
    % rows columns:
    % {'Group','Figure','Variable','Model','MAE','MBE','RMSE','R','R2','N'}

    variables = {'wind speed','wind direction','TKE 10min'};
    varTags   = {'wind_speed','wind_direction','TKE_10min'};
    yLabelsMAE  = {'MAE (m/s)','MAE (deg)','MAE (m^2/s^2)'};
    yLabelsRMSE = {'RMSE (m/s)','RMSE (deg)','RMSE (m^2/s^2)'};

    heights = z_exp(:);

    for iv = 1:length(variables)

        vname = variables{iv};

        maeBefore  = nan(size(heights));
        maeAfter   = nan(size(heights));
        rmseBefore = nan(size(heights));
        rmseAfter  = nan(size(heights));
        rBefore    = nan(size(heights));
        rAfter     = nan(size(heights));

        for ih = 1:length(heights)

            hgt = heights(ih);
            groupName = sprintf('%dm',hgt);
            figName = sprintf('height_%03dm_time_series',hgt);

            ib = findMetricRow(rows,groupName,figName,vname,'LES/DDES');
            ia = findMetricRow(rows,groupName,figName,vname,'LES/DDES lag-corrected');

            if ib < 1 || ia < 1
                continue;
            end

            maeBefore(ih)  = rows{ib,5};
            maeAfter(ih)   = rows{ia,5};
            rmseBefore(ih) = rows{ib,7};
            rmseAfter(ih)  = rows{ia,7};
            rBefore(ih)    = rows{ib,8};
            rAfter(ih)     = rows{ia,8};
        end

        maeImp = safeImprovementPercent(maeBefore,maeAfter);
        rmseImp = safeImprovementPercent(rmseBefore,rmseAfter);
        rDelta = rAfter - rBefore;

        % Main comparison figure: before/after error and improvement by height.
        figure('Visible','off','Position',[100 100 1200 850]);

        subplot(2,2,1);
        plot(heights,maeBefore,'ro-','LineWidth',1.2); hold on;
        plot(heights,maeAfter,'mo--','LineWidth',1.2);
        xlabel('Height (m)');
        ylabel(yLabelsMAE{iv});
        title([vname ' MAE before/after lag correction']);
        legend('Before','After','Location','best');
        grid on;

        subplot(2,2,2);
        plot(heights,rmseBefore,'ro-','LineWidth',1.2); hold on;
        plot(heights,rmseAfter,'mo--','LineWidth',1.2);
        xlabel('Height (m)');
        ylabel(yLabelsRMSE{iv});
        title([vname ' RMSE before/after lag correction']);
        legend('Before','After','Location','best');
        grid on;

        subplot(2,2,3);
        bar(heights,maeImp);
        xlabel('Height (m)');
        ylabel('MAE improvement (%)');
        title('Positive means MAE is reduced');
        grid on;

        subplot(2,2,4);
        bar(heights,rmseImp);
        xlabel('Height (m)');
        ylabel('RMSE improvement (%)');
        title('Positive means RMSE is reduced');
        grid on;

        saveas(gcf,fullfile(outFolder,[varTags{iv} '_before_after_by_height.png']));
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_before_after_by_height.fig']));
        close(gcf);

        % R comparison figure.
        figure('Visible','off','Position',[100 100 900 500]);
        plot(heights,rBefore,'ro-','LineWidth',1.2); hold on;
        plot(heights,rAfter,'mo--','LineWidth',1.2);
        xlabel('Height (m)');
        ylabel('R or circular agreement');
        title([vname ' R before/after lag correction']);
        legend('Before','After','Location','best');
        grid on;

        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_before_after_by_height.png']));
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_before_after_by_height.fig']));
        close(gcf);

        % R change figure.
        figure('Visible','off','Position',[100 100 900 500]);
        bar(heights,rDelta);
        xlabel('Height (m)');
        ylabel('After - Before');
        title([vname ' R change after lag correction']);
        grid on;

        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_change_by_height.png']));
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_change_by_height.fig']));
        close(gcf);
    end
end

function imp = safeImprovementPercent(before,after)
    % Positive value means the error becomes smaller after correction.
    imp = nan(size(before));
    ok = ~isnan(before) & ~isnan(after) & abs(before) > 0;
    imp(ok) = (before(ok) - after(ok)) ./ abs(before(ok)) * 100;
end

function parts = splitString(str,delim)
    parts = {};
    remain = str;
    while true
        k = strfind(remain,delim);
        if isempty(k)
            parts{end+1} = remain;
            break;
        else
            parts{end+1} = remain(1:k(1)-1);
            remain = remain(k(1)+length(delim):end);
        end
    end
end


function rows = calcTKERatioDiagnostic(diagHeight,zObs,OBS,zWRF,WRF,LES,LES_CORR)
    % Values are from the 1h profile figure.
    obsTKE = interp1(zObs,OBS.TKE,diagHeight,'linear',NaN);
    wrfTKE = interp1(zWRF(1:length(WRF.TKE)),WRF.TKE,diagHeight,'linear',NaN);
    lesTKE = interp1(LES.z,LES.TKE,diagHeight,'linear',NaN);
    lesShiftTKE = interp1(LES_CORR.z,LES_CORR.TKE,diagHeight,'linear',NaN);

    rows = {};
    rows(end+1,:) = {'Height_m','OBS_TKE','WRF_TKE','LES_TKE','LES_shifted_TKE', ...
                     'LES_over_OBS','LES_shifted_over_OBS','LES_over_WRF','LES_shifted_over_WRF'};

    rows(end+1,:) = {diagHeight,obsTKE,wrfTKE,lesTKE,lesShiftTKE, ...
                     safeRatio(lesTKE,obsTKE),safeRatio(lesShiftTKE,obsTKE), ...
                     safeRatio(lesTKE,wrfTKE),safeRatio(lesShiftTKE,wrfTKE)};
end


function rows = calcUVWRatioDiagnostic(diagHeight,zObs,OBS,zWRF,WRF,LES,LES_CORR)
    % Values are from the 1h profile figure.
    % Ratios are calculated in the same way as the TKE diagnostic.
    % Note: component ratios can be sensitive if OBS or WRF component values
    % are close to zero, especially for vertical velocity w.
    rows = {};
    rows(end+1,:) = {'Height_m','Component','OBS_value','WRF_value','LES_value','LES_shifted_value', ...
                     'LES_over_OBS','LES_shifted_over_OBS','LES_over_WRF','LES_shifted_over_WRF'};

    compNames = {'u','v','w'};
    obsFields = {'U','V','W'};
    wrfFields = {'U','V','W'};
    lesFields = {'u','v','w'};

    for ic = 1:length(compNames)
        obsVal = interp1(zObs,OBS.(obsFields{ic}),diagHeight,'linear',NaN);
        wrfVal = interp1(zWRF,WRF.(wrfFields{ic}),diagHeight,'linear',NaN);
        lesVal = interp1(LES.z,LES.(lesFields{ic}),diagHeight,'linear',NaN);
        lesShiftVal = interp1(LES_CORR.z,LES_CORR.(lesFields{ic}),diagHeight,'linear',NaN);

        rows(end+1,:) = {diagHeight,compNames{ic},obsVal,wrfVal,lesVal,lesShiftVal, ...
                         safeRatio(lesVal,obsVal),safeRatio(lesShiftVal,obsVal), ...
                         safeRatio(lesVal,wrfVal),safeRatio(lesShiftVal,wrfVal)};
    end
end

function r = safeRatio(a,b)
    if isnan(a) || isnan(b) || b == 0
        r = NaN;
    else
        r = a/b;
    end
end

function writeDiagnosticCSV(filename,rows)
    fid = fopen(filename,'w');
    for i = 1:size(rows,1)
        for j = 1:size(rows,2)
            if j > 1
                fprintf(fid,',');
            end
            val = rows{i,j};
            if isnumeric(val)
                fprintf(fid,'%.10g',val);
            else
                fprintf(fid,'"%s"',strrep(val,'"','""'));
            end
        end
        fprintf(fid,'\n');
    end
    fclose(fid);
end

function writeDiagnosticTXT(filename,rows,noteText)
    % Write diagnostic rows as a readable tab-separated txt file.
    if nargin < 3
        noteText = '';
    end

    fid = fopen(filename,'w');
    if fid < 0
        warning('Cannot open txt diagnostic file: %s',filename);
        return;
    end

    if ~isempty(noteText)
        fprintf(fid,'Note: %s\n\n',noteText);
    end

    for i = 1:size(rows,1)
        for j = 1:size(rows,2)
            if j > 1
                fprintf(fid,'\t');
            end
            val = rows{i,j};
            if isnumeric(val)
                if isnan(val)
                    fprintf(fid,'NaN');
                else
                    fprintf(fid,'%.10g',val);
                end
            else
                fprintf(fid,'%s',val);
            end
        end
        fprintf(fid,'\n');
    end

    fclose(fid);
end

function writeCombinedDiagnosticTXT(filename,tkeRows,uvwRows,noteText)
    % Write TKE and U/V/W diagnostics into one txt file for quick checking.
    if nargin < 4
        noteText = '';
    end

    fid = fopen(filename,'w');
    if fid < 0
        warning('Cannot open combined txt diagnostic file: %s',filename);
        return;
    end

    if ~isempty(noteText)
        fprintf(fid,'Note: %s\n\n',noteText);
    end

    fprintf(fid,'[TKE ratio diagnostic]\n');
    writeRowsToOpenedTXT(fid,tkeRows);

    fprintf(fid,'\n[U/V/W ratio diagnostic]\n');
    writeRowsToOpenedTXT(fid,uvwRows);

    fclose(fid);
end

function writeRowsToOpenedTXT(fid,rows)
    for i = 1:size(rows,1)
        for j = 1:size(rows,2)
            if j > 1
                fprintf(fid,'\t');
            end
            val = rows{i,j};
            if isnumeric(val)
                if isnan(val)
                    fprintf(fid,'NaN');
                else
                    fprintf(fid,'%.10g',val);
                end
            else
                fprintf(fid,'%s',val);
            end
        end
        fprintf(fid,'\n');
    end
end

function printTKERatioDiagnostic(rows)
    if size(rows,1) < 2
        return;
    end
    v = rows(2,:);
    fprintf('\nTKE ratio diagnostic at %.0f m, 1h profile:\n',v{1});
    fprintf('  OBS TKE           = %.6g\n',v{2});
    fprintf('  WRF TKE           = %.6g\n',v{3});
    fprintf('  LES/DDES TKE      = %.6g\n',v{4});
    fprintf('  LES/DDES shifted  = %.6g\n',v{5});
    fprintf('  LES/DDES / OBS         = %.6g\n',v{6});
    fprintf('  LES/DDES shifted / OBS = %.6g\n',v{7});
    fprintf('  LES/DDES / WRF         = %.6g\n',v{8});
    fprintf('  LES/DDES shifted / WRF = %.6g\n\n',v{9});
end

function printUVWRatioDiagnostic(rows)
    if size(rows,1) < 2
        return;
    end
    fprintf('\nU/V/W ratio diagnostic at %.0f m, 1h profile:\n',rows{2,1});
    for i = 2:size(rows,1)
        v = rows(i,:);
        fprintf('  Component %s:\n',v{2});
        fprintf('    OBS %s              = %.6g\n',v{2},v{3});
        fprintf('    WRF %s              = %.6g\n',v{2},v{4});
        fprintf('    LES/DDES %s         = %.6g\n',v{2},v{5});
        fprintf('    LES/DDES shifted %s = %.6g\n',v{2},v{6});
        fprintf('    LES/DDES / OBS         = %.6g\n',v{7});
        fprintf('    LES/DDES shifted / OBS = %.6g\n',v{8});
        fprintf('    LES/DDES / WRF         = %.6g\n',v{9});
        fprintf('    LES/DDES shifted / WRF = %.6g\n',v{10});
    end
    fprintf('\n');
end

function writeMetricsCSV(filename,headers,rows)
    fid = fopen(filename,'w');
    for j = 1:length(headers)
        if j > 1
            fprintf(fid,',');
        end
        fprintf(fid,'%s',headers{j});
    end
    fprintf(fid,'\n');

    for i = 1:size(rows,1)
        for j = 1:size(rows,2)
            if j > 1
                fprintf(fid,',');
            end
            val = rows{i,j};
            if isnumeric(val) || islogical(val)
                fprintf(fid,'%.10g',double(val));
            else
                fprintf(fid,'"%s"',strrep(val,'"','""'));
            end
        end
        fprintf(fid,'\n');
    end
    fclose(fid);
end
