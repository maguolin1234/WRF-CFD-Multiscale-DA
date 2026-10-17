function windshear_4_5_lag_corrected_manual_checked_merged_two_cases_v5
% R2014a-compatible merged version.
% Run by typing: windshear_4_5_lag_corrected_manual_checked_merged_two_cases_v4
%
% Purpose:
%   Merge the two previous scripts into one script.
%   OBS is still read only once.
%   Two WRF cases, two CFD/LES cases, and two lag-corrected CFD/LES curves
%   are plotted on the same figures and written into the same metrics files.
close all;
clc;

%% ========================================================================
%  Merged script, small-change logic:
%  1) Keep the original plotting/statistics workflow.
%  2) Expand one WRF + one CFD/LES + one shifted CFD/LES into:
%       WRF-1, WRF-2, CFD-1, CFD-2, CFD-1 shifted, CFD-2 shifted.
%  3) OBS data are unchanged and shared by the two cases.
%  4) Profile figures, time-series figures, metrics CSV files, before/after
%     figures, and 100 m TKE diagnostic are still produced.
%
%  Important for RADIR*.csv:
%  - Put the instantaneous RADIR40.csv, RADIR60.csv, ... of CFD case 1 in
%    caseCfg(1).radirFolder.
%  - Put the instantaneous RADIR40.csv, RADIR60.csv, ... of CFD case 2 in
%    caseCfg(2).radirFolder.
%  - Do not put both cases in the same folder with the same RADIR*.csv names,
%    otherwise the two CFD time-series curves will be identical.
%% ========================================================================

%% --------------------- user settings ------------------------------------
caseTitle = 'Mile 2023-09-17 04:00-05:00';

% ===== Common target time window =====
% RADIR40.csv uses t = 3600 as Beijing time 2023-09-17 04:00.
targetStartSec = 3600;
targetEndSec   = 7200;
targetDurationSec = targetEndSec - targetStartSec;
radirTimeRange = [targetStartSec targetEndSec];

% ===== Two WRF + two CFD/LES cases =====
caseCfg(1).tag = 'case1_without_nudging';
caseCfg(1).wrfLabel = 'WRF-1 without nudging';
caseCfg(1).lesLabel = 'CFD-1 without nudging';
caseCfg(1).corrLabel = 'CFD-1 without nudging shifted';
caseCfg(1).wrfRoot = 'C:\PAPER2_DATA\tian\shujuchuli\GW\nudging\mile\meso\mile2_USGS_1km_without_nudging';
caseCfg(1).lesRoot = 'C:\PAPER2_DATA\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_without_nudging_wrf\sets';

% WRF time indices for case 1. Modify these two lines directly if needed.
caseCfg(1).wrfTimeStart = (24+20-8)*1620*2;
caseCfg(1).wrfTimeEnd   = (24+21-8)*1620*2;

% LES/CFD set ids and labels for case 1. Modify these directly if needed.
caseCfg(1).lesSetIds = [3590 4190 4790 5390 5990 6590 7190];
caseCfg(1).lesSetEndSec = [3600 4200 4800 5400 6000 6600 7200];
caseCfg(1).lesPeriodLabels = {'3000-3600s','3600-4200s','4200-4800s','4800-5400s','5400-6000s','6000-6600s','6600-7200s'};

% Change this folder to the folder containing RADIR40.csv, RADIR60.csv, ...
% for CFD case 1.
caseCfg(1).radirFolder = 'C:\PAPER2_DATA\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_without_nudging_wrf';

caseCfg(2).tag = 'case2_with_nudging';
caseCfg(2).wrfLabel = 'WRF-2 with nudging';
caseCfg(2).lesLabel = 'CFD-2 with nudging';
caseCfg(2).corrLabel = 'CFD-2 with nudging shifted';
caseCfg(2).wrfRoot = 'C:\PAPER2_DATA\tian\shujuchuli\GW\nudging\mile\meso\mile2_SRTM_200m_with_nudging';
caseCfg(2).lesRoot = 'C:\PAPER2_DATA\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf\sets';

% WRF time indices for case 2. Modify these two lines directly if needed.
caseCfg(2).wrfTimeStart = (24+20-8-16)*22500+1;
caseCfg(2).wrfTimeEnd   = (24+21-8-16)*22500-1;

% LES/CFD set ids and labels for case 2. Modify these directly if needed.
caseCfg(2).lesSetIds = [3590 4190 4790 5390 5990 6590 7190];
caseCfg(2).lesSetEndSec = [3600 4200 4800 5400 6000 6600 7200];
caseCfg(2).lesPeriodLabels = {'3000-3600s','3600-4200s','4200-4800s','4800-5400s','5400-6000s','6000-6600s','6600-7200s'};

% Change this folder to the folder containing RADIR40.csv, RADIR60.csv, ...
% for CFD case 2.
caseCfg(2).radirFolder = 'C:\PAPER2_DATA\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf';

nCase = length(caseCfg);

% Complete case-specific LES timing fields.
% Use a temporary structure array because MATLAB does not allow assigning
% a structure with new fields back into an existing structure array element.
caseCfgTimed = repmat(completeCaseTiming(caseCfg(1),targetStartSec),1,nCase);
for ic = 2:nCase
    caseCfgTimed(ic) = completeCaseTiming(caseCfg(ic),targetStartSec);
end
caseCfg = caseCfgTimed;
clear caseCfgTimed;

% OBS Excel file. First try the file in the current folder, then fallback.
obsFile = '弥勒20230917.xlsx';
if ~exist(obsFile,'file')
    obsFile = 'C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx';
end
obsSheet = '弥勒20230917';

% Time-lag estimation setting for CFD/LES relative to OBS.
lagSearchRangeSec = [0 1800];
lagStepSec = 10;
lagSmoothWindowSec = 60;
minOverlapRatio = 0.50;
minReliableScore = 0.30;
plotLagCorrectedLES = true;

% ===== Manual unified lag used for correction =====
useManualLagForCorrection = true;
manualLagMin = 10;                % <<< change this unified lag time here
manualLagSec = manualLagMin*60;

% Output folder
outDir = fullfile(pwd,'output_LES_OBS_4_5_lag_corrected_manual_checked_two_cases_compare');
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
useObsWForTKE = true;

% Axis settings
cap = 5;

%% --------------------- read two WRF cases and two CFD/LES cases ----------
for ic = 1:nCase
    fprintf('\nReading %s ...\n',caseCfg(ic).tag);
    caseData(ic).cfg = caseCfg(ic);
    caseData(ic).WRFData = readWRFCase(caseCfg(ic),targetDurationSec);
    caseData(ic).LESData = readLESCase(caseCfg(ic),targetStartSec,targetEndSec,targetDurationSec,z_exp);
end

%% --------------------- OBS data from Excel ------------------------------
obsMat = xlsread(obsFile,obsSheet,'Q13:DE86411');
timeMat = xlsread(obsFile,obsSheet,'DI13:DK86411'); %#ok<NASGU> % HH MM SS

wind_speed_exp     = obsMat(:,1:8:end);
wind_direction_exp = obsMat(:,2:8:end);
windspeed_u_exp    = obsMat(:,3:8:end);
windspeed_v_exp    = obsMat(:,4:8:end);
windspeed_w_exp    = obsMat(:,5:8:end);

obsIdxAll = time_start_exp:time_end_exp;
obsBlocks = makeBlocks(obsIdxAll,6);

OBS_1h = calcObsProfile(wind_speed_exp,wind_direction_exp,windspeed_u_exp,windspeed_v_exp,windspeed_w_exp,obsIdxAll,useObsWForTKE);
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

%% --------------------- metrics containers -------------------------------
metricsRows = {};
tsMetricsRows = {};
headers = {'Group','Figure','Variable','Model','MAE','MBE','RMSE','R','R2','N'};
lagRows = {};
lagHeaders = {'Case','Height','Variable','LagSec','LagMin','BestScore','RMSE_after_shift','N','Reliable','Definition'};

%% --------------------- height-wise time-series plots + metrics ----------
for iz = 1:length(z_exp)
    hgt = z_exp(iz);
    obsIdx = obsIdxAll;
    tOBS = (0:length(obsIdx)-1)';
    WS_OBS_ts = wind_speed_exp(obsIdx,iz);
    WD_OBS_ts = wind_direction_exp(obsIdx,iz);

    [tObsBlock, TKE_OBS_blk] = blockTKEFromObs(obsBlocks,windspeed_u_exp(:,iz),windspeed_v_exp(:,iz),windspeed_w_exp(:,iz),useObsWForTKE);

    % Prepare per-case time-series data for plotting.
    tsCase = repmat(emptyTSCase(),1,nCase);

    for ic = 1:nCase
        cfg = caseData(ic).cfg;
        W = caseData(ic).WRFData;
        L = caseData(ic).LESData;

        % WRF time series at current height.
        UWRF_ts = interp1(W.x,W.u(W.wrfIdxAll,:)',hgt,'linear',NaN)';
        VWRF_ts = interp1(W.x,W.v(W.wrfIdxAll,:)',hgt,'linear',NaN)';
        WS_WRF_ts = sqrt(UWRF_ts.^2 + VWRF_ts.^2);
        WD_WRF_ts = mod(270-atan2(VWRF_ts,UWRF_ts)/pi*180,360);
        WS_WRF_interp = interp1(W.tWRF,WS_WRF_ts,tOBS,'linear',NaN);
        WD_WRF_interp = interpDirection(W.tWRF,WD_WRF_ts,tOBS);

        tsCase(ic).wrfExists = true;
        tsCase(ic).tWRF = W.tWRF;
        tsCase(ic).WS_WRF_ts = WS_WRF_ts;
        tsCase(ic).WD_WRF_ts = WD_WRF_ts;

        figName = sprintf('height_%03dm_time_series',hgt);
        tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'wind speed',cfg.wrfLabel,WS_WRF_interp,WS_OBS_ts,false);
        tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'wind direction',cfg.wrfLabel,WD_WRF_interp,WD_OBS_ts,true);

        % CFD/LES time series from RADIR*.csv.
        radirFile = fullfile(cfg.radirFolder,sprintf('RADIR%d.csv',hgt));
        if ~exist(radirFile,'file')
            fprintf('Skip %s height %dm: %s not found. WRF is still plotted.\n',cfg.lesLabel,hgt,radirFile);
            continue;
        end

        A = csvread(radirFile,1,0);
        tRaw = A(:,1);
        UxRaw = A(:,5);
        UyRaw = A(:,6);
        UzRaw = A(:,7); %#ok<NASGU>

        keep = tRaw >= radirTimeRange(1) & tRaw <= radirTimeRange(2);
        tLES = tRaw(keep) - radirTimeRange(1);
        UxLES = UxRaw(keep);
        UyLES = UyRaw(keep);

        WS_LES_ts = sqrt(UxLES.^2 + UyLES.^2);
        WD_LES_ts = mod(270-atan2(UyLES,UxLES)/pi*180,360);
        plotKeepLES = tLES >= 0 & tLES <= targetDurationSec;

        WS_LES_interp = interp1(tLES,WS_LES_ts,tOBS,'linear',NaN);
        WD_LES_interp = interpDirection(tLES,WD_LES_ts,tOBS);

        lagWS = estimateLagScanRobust(tLES,WS_LES_ts,tOBS,WS_OBS_ts,lagSearchRangeSec,lagStepSec,lagSmoothWindowSec,minOverlapRatio);
        if useManualLagForCorrection
            lagApplySec = manualLagSec;
        else
            lagApplySec = lagWS.lagSec;
        end

        WS_LES_lag = interp1(tLES-lagApplySec,WS_LES_ts,tOBS,'linear',NaN);
        WD_LES_lag = interpDirection(tLES-lagApplySec,WD_LES_ts,tOBS);

        tBlock = L.lesBlockCenterSec;
        TKE_LES_blk = L.LES_TKE_at_obs(:,iz);
        tBlockShifted = tBlock - lagApplySec;
        keepShiftTKE = tBlockShifted >= 0 & tBlockShifted <= targetDurationSec;
        TKE_OBS_for_LES = interp1(tObsBlock,TKE_OBS_blk,tBlock,'linear',NaN);
        TKE_OBS_for_shift = interp1(tObsBlock,TKE_OBS_blk,tBlockShifted(keepShiftTKE),'linear',NaN);

        tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'wind speed',cfg.lesLabel,WS_LES_interp,WS_OBS_ts,false);
        tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'wind speed',cfg.corrLabel,WS_LES_lag,WS_OBS_ts,false);
        tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'wind direction',cfg.lesLabel,WD_LES_interp,WD_OBS_ts,true);
        tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'wind direction',cfg.corrLabel,WD_LES_lag,WD_OBS_ts,true);
        tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'TKE 10min',cfg.lesLabel,TKE_LES_blk,TKE_OBS_for_LES,false);
        tsMetricsRows = addMetric(tsMetricsRows,sprintf('%dm',hgt),figName,'TKE 10min',cfg.corrLabel,TKE_LES_blk(keepShiftTKE),TKE_OBS_for_shift,false);

        lagRows(end+1,:) = {cfg.tag,sprintf('%dm',hgt),'wind speed estimated',lagWS.lagSec,lagWS.lagSec/60,lagWS.score,lagWS.rmse,lagWS.N,double(lagWS.score>=minReliableScore),'estimated only; correction uses manualLagMin if enabled'};
        lagRows(end+1,:) = {cfg.tag,sprintf('%dm',hgt),'wind speed used',lagApplySec,lagApplySec/60,NaN,NaN,NaN,1,'unified lag used for corrected time series and corrected profiles'};

        tsCase(ic).lesExists = true;
        tsCase(ic).tLES = tLES;
        tsCase(ic).plotKeepLES = plotKeepLES;
        tsCase(ic).WS_LES_ts = WS_LES_ts;
        tsCase(ic).WD_LES_ts = WD_LES_ts;
        tsCase(ic).WS_LES_lag = WS_LES_lag;
        tsCase(ic).WD_LES_lag = WD_LES_lag;
        tsCase(ic).tBlock = tBlock;
        tsCase(ic).TKE_LES_blk = TKE_LES_blk;
        tsCase(ic).tBlockShifted = tBlockShifted;
        tsCase(ic).keepShiftTKE = keepShiftTKE;
        tsCase(ic).lagApplySec = lagApplySec;
        tsCase(ic).lagWS = lagWS;

        % Save lag-score curve per case and per height.
        figure('Visible','off','Position',[100 100 900 500]);
        plot(lagWS.lags/60,lagWS.scores,'k-o'); hold on;
        plot(lagWS.lagSec/60,lagWS.score,'ro','MarkerFaceColor','r');
        xlabel('CFD/LES positive delay lag (min)');
        ylabel('anomaly correlation score');
        title(sprintf('%s lag scan at %dm, estimated best = %.2f min, manual used = %.2f min, score = %.3f',cfg.lesLabel,hgt,lagWS.lagSec/60,lagApplySec/60,lagWS.score));
        grid on;
        saveas(gcf,fullfile(tsDir,sprintf('height_%03dm_%s_lag_scan.png',hgt,cfg.tag)));
        saveas(gcf,fullfile(tsDir,sprintf('height_%03dm_%s_lag_scan.fig',hgt,cfg.tag)));
        close(gcf);
    end

    % Plot one merged figure per height: WS, WD, TKE.
    figName = sprintf('height_%03dm_time_series',hgt);
    plotMergedTimeSeriesFigure(tsDir,figName,hgt,caseTitle,caseData,tsCase,tOBS,WS_OBS_ts,WD_OBS_ts,tObsBlock,TKE_OBS_blk,plotLagCorrectedLES);
end

%% --------------------- corrected profile plots + metrics -----------------
% Plot all available 10-min profile groups. OBS is shared; two WRF profiles,
% two CFD/LES profiles, and two shifted CFD/LES profiles are placed together.
for ib = 1:6
    models = buildProfileModelsForBlock(caseData,ib,z_exp,manualLagSec);
    if isempty(models)
        continue;
    end
    tag = sprintf('10min_%02d',ib);
    titleStr = sprintf('%s, block %d',caseTitle,ib);
    metricsRows = plotEightProfilesCorrMulti(tag,titleStr,profileDir,metricsRows,z_exp,OBS_10(ib),models,z_obj,u_obj,I_obj,cap);
end

% Plot one 1-hour profile group.
models = buildProfileModelsFor1h(caseData,z_exp,manualLagSec,targetDurationSec);
tag = '1h_mean';
titleStr = sprintf('%s, 1h mean from valid CFD/LES sets',caseTitle);
metricsRows = plotEightProfilesCorrMulti(tag,titleStr,profileDir,metricsRows,z_exp,OBS_1h,models,z_obj,u_obj,I_obj,cap);

%% --------------------- output metrics and summary figures ----------------
writeMetricsCSV(fullfile(metricDir,'profile_metrics.csv'),headers,metricsRows);
writeMetricsCSV(fullfile(metricDir,'time_series_metrics.csv'),headers,tsMetricsRows);
writeMetricsCSV(fullfile(metricDir,'lag_summary.csv'),lagHeaders,lagRows);

modelPairs = buildModelPairs(caseData);
writeMetricComparisonCSVMulti(fullfile(metricDir,'profile_metrics_before_after.csv'),metricsRows,modelPairs);
writeMetricComparisonCSVMulti(fullfile(metricDir,'time_series_metrics_before_after.csv'),tsMetricsRows,modelPairs);

profileMetricFigDir = fullfile(metricDir,'profile_before_after_figures');
makeDir(profileMetricFigDir);
plotProfileBeforeAfterByGroupMulti(profileMetricFigDir,metricsRows,modelPairs);

tsMetricFigDir = fullfile(metricDir,'time_series_before_after_figures');
makeDir(tsMetricFigDir);
plotTimeSeriesBeforeAfterByHeightMulti(tsMetricFigDir,tsMetricsRows,z_exp,modelPairs);

% Diagnostic: 100 m TKE ratios for each case.
diagHeight = 100;
diagRows = calcTKERatioDiagnosticMulti(diagHeight,z_exp,OBS_1h,caseData,manualLagSec,targetDurationSec);
writeDiagnosticCSV(fullfile(metricDir,'diagnostic_TKE_ratio_100m.csv'),diagRows);
printTKERatioDiagnosticMulti(diagRows);

fprintf('\nDone. Merged figures, metrics, and lag summary are saved in:\n%s\n',outDir);

end

%% ========================================================================
%% merged-version helper functions
%% ========================================================================

function cfg = completeCaseTiming(cfg,targetStartSec)
    % Build LES/CFD timing fields inside each case.
    % This keeps lesSetIds, labels, and WRF time indices editable in caseCfg.
    if length(cfg.lesSetEndSec) ~= length(cfg.lesSetIds)
        error('For %s, lesSetEndSec must have the same length as lesSetIds.',cfg.tag);
    end
    cfg.lesBlockStartSec = cfg.lesSetEndSec - 600;
    cfg.lesBlockEndSec = cfg.lesSetEndSec;
    cfg.lesBlockCenterAbsSec = 0.5*(cfg.lesBlockStartSec + cfg.lesBlockEndSec);
    cfg.lesBlockCenterRelSec = cfg.lesBlockCenterAbsSec - targetStartSec;

    if ~isfield(cfg,'lesPeriodLabels') || length(cfg.lesPeriodLabels) ~= length(cfg.lesSetIds)
        tmpLabels = cell(1,length(cfg.lesSetIds));
        for ii = 1:length(cfg.lesSetIds)
            tmpLabels{ii} = sprintf('%d-%ds',cfg.lesBlockStartSec(ii),cfg.lesBlockEndSec(ii));
        end
        cfg.lesPeriodLabels = tmpLabels;
    end
end

function W = readWRFCase(cfg,targetDurationSec)
    data_U   = load(fullfile(cfg.wrfRoot,'last1','t001.d04.UU'));
    data_V   = load(fullfile(cfg.wrfRoot,'last1','t001.d04.VV'));
    data_W   = load(fullfile(cfg.wrfRoot,'last1','t001.d04.WW'));
    data_Z   = load(fullfile(cfg.wrfRoot,'last1','zz.txt'));
    data_hgt = load(fullfile(cfg.wrfRoot,'last1','hgt.txt'));
    data_tke = load(fullfile(cfg.wrfRoot,'tke20.txt'));

    [~,n] = size(data_U);
    W.x = data_Z - data_hgt;
    W.x = W.x(:);
    data_tke = data_tke(:);
    W.data_tke = data_tke(1:min(length(data_tke),length(W.x)));

    W.u = data_U(:,2:n);
    W.v = data_V(:,2:n);
    W.w = data_W(:,2:n);

    time_start = cfg.wrfTimeStart;
    time_end   = cfg.wrfTimeEnd;
    W.wrfIdxAll = time_start:time_end;
    if min(W.wrfIdxAll) < 1 || max(W.wrfIdxAll) > size(W.u,1)
        error('WRF time indices are out of range for %s. Check cfg.wrfTimeStart and cfg.wrfTimeEnd.',cfg.tag);
    end
    W.tWRF = linspace(0,targetDurationSec,length(W.wrfIdxAll))';

    Umag_all = sqrt(W.u(W.wrfIdxAll,:).^2 + W.v(W.wrfIdxAll,:).^2);
    W.WRF_1h.WS  = mean(Umag_all,1)';
    W.WRF_1h.U   = mean(W.u(W.wrfIdxAll,:),1)';
    W.WRF_1h.V   = mean(W.v(W.wrfIdxAll,:),1)';
    W.WRF_1h.W   = mean(W.w(W.wrfIdxAll,:),1)';
    W.WRF_1h.WD  = mod(270-atan2(W.WRF_1h.V,W.WRF_1h.U)/pi*180,360);
    W.WRF_1h.TKE = W.data_tke(:);

    wrfBlocks = makeBlocks(W.wrfIdxAll,6);
    for ip = 1:6
        idx = wrfBlocks{ip};
        tmpUmag = sqrt(W.u(idx,:).^2 + W.v(idx,:).^2);
        W.WRF_10(ip).WS = mean(tmpUmag,1)';
        W.WRF_10(ip).U  = mean(W.u(idx,:),1)';
        W.WRF_10(ip).V  = mean(W.v(idx,:),1)';
        W.WRF_10(ip).W  = mean(W.w(idx,:),1)';
        W.WRF_10(ip).WD = mod(270-atan2(W.WRF_10(ip).V,W.WRF_10(ip).U)/pi*180,360);
        W.WRF_10(ip).TKE = W.data_tke(:);
    end
end

function L = readLESCase(cfg,targetStartSec,targetEndSec,targetDurationSec,z_exp)
    lesSetIds = cfg.lesSetIds;
    lesBlockStartSec = cfg.lesBlockStartSec;
    lesBlockEndSec = cfg.lesBlockEndSec;
    lesBlockCenterRelSec = cfg.lesBlockCenterRelSec;
    L.lesSetIds = lesSetIds;
    L.lesSetEndSec = cfg.lesSetEndSec;
    L.lesBlockStartSec = lesBlockStartSec;
    L.lesBlockEndSec = lesBlockEndSec;
    L.lesBlockCenterRelSec = lesBlockCenterRelSec;
    L.lesPeriodLabels = cfg.lesPeriodLabels;

    L.validLES = false(size(lesSetIds));
    for ip = 1:length(lesSetIds)
        setId = lesSetIds(ip);
        setFolder = fullfile(cfg.lesRoot,num2str(setId));
        Ufile = fullfile(setFolder,'radir_U_UMean.csv');
        Rfile = fullfile(setFolder,'radir_RMean_uuMean_uuRTotal.csv');

        L.LES_10(ip).setId = setId;
        L.LES_10(ip).z = [];
        L.LES_10(ip).u = [];
        L.LES_10(ip).v = [];
        L.LES_10(ip).w = [];
        L.LES_10(ip).WS = [];
        L.LES_10(ip).WD = [];
        L.LES_10(ip).TI = [];
        L.LES_10(ip).TKE = [];

        if ~exist(Ufile,'file') || ~exist(Rfile,'file')
            fprintf('Skip %s LES set %d: U/R profile file not found.\n',cfg.tag,setId);
            continue;
        end

        Udat = csvread(Ufile,1,0);
        Rdat = csvread(Rfile,1,0);
        L.validLES(ip) = true;

        L.LES_10(ip).z = Udat(:,1)-Udat(1,1);
        L.LES_10(ip).u = Udat(:,5);
        L.LES_10(ip).v = Udat(:,6);
        L.LES_10(ip).w = Udat(:,7);
        L.LES_10(ip).WS = sqrt(L.LES_10(ip).u.^2 + L.LES_10(ip).v.^2);
        L.LES_10(ip).WD = mod(270-atan2(L.LES_10(ip).v,L.LES_10(ip).u)/pi*180,360);

        L.LES_10(ip).uuR = Rdat(:,14);
        L.LES_10(ip).vvR = Rdat(:,17);
        L.LES_10(ip).wwR = Rdat(:,19);
        L.LES_10(ip).Iu = sqrt(L.LES_10(ip).uuR ./ L.LES_10(ip).WS.^2);
        L.LES_10(ip).Iv = sqrt(L.LES_10(ip).vvR ./ L.LES_10(ip).WS.^2);
        L.LES_10(ip).Iw = sqrt(L.LES_10(ip).wwR ./ L.LES_10(ip).WS.^2);
        L.LES_10(ip).TI = sqrt(1/3*(L.LES_10(ip).Iu.^2 + L.LES_10(ip).Iv.^2 + L.LES_10(ip).Iw.^2));
        L.LES_10(ip).TKE = 0.5*(L.LES_10(ip).uuR + L.LES_10(ip).vvR + L.LES_10(ip).wwR);
    end

    profileIdx = find(L.validLES & lesBlockEndSec > targetStartSec & lesBlockStartSec < targetEndSec);
    profileObsBlock = round((lesBlockStartSec(profileIdx)-targetStartSec)/600) + 1;
    keepProfile = profileObsBlock >= 1 & profileObsBlock <= 6;
    L.profileIdx = profileIdx(keepProfile);
    L.profileObsBlock = profileObsBlock(keepProfile);

    if isempty(L.profileIdx)
        warning('No valid LES set profile is available for %s during the 04:00-05:00 period.',cfg.tag);
        L.LES_1h.z = z_exp(:);
        L.LES_1h.WS = nan(size(z_exp(:)));
        L.LES_1h.WD = nan(size(z_exp(:)));
        L.LES_1h.TI = nan(size(z_exp(:)));
        L.LES_1h.TKE = nan(size(z_exp(:)));
    else
        z_simu = L.LES_10(L.profileIdx(1)).z;
        L.LES_1h.z = z_simu;
        L.LES_1h.WS  = mean(cat(2,L.LES_10(L.profileIdx).WS),2);
        L.LES_1h.WD  = meanDirection(cat(2,L.LES_10(L.profileIdx).WD),2);
        L.LES_1h.TI  = mean(cat(2,L.LES_10(L.profileIdx).TI),2);
        L.LES_1h.TKE = mean(cat(2,L.LES_10(L.profileIdx).TKE),2);
    end

    lesTKEIdx = find(L.validLES & lesBlockCenterRelSec >= 0 & lesBlockCenterRelSec <= targetDurationSec);
    L.lesBlockCenterSec = lesBlockCenterRelSec(lesTKEIdx)';
    L.LES_TKE_at_obs = nan(length(lesTKEIdx),length(z_exp));
    for jj = 1:length(lesTKEIdx)
        ip = lesTKEIdx(jj);
        L.LES_TKE_at_obs(jj,:) = interp1(L.LES_10(ip).z,L.LES_10(ip).TKE,z_exp,'linear',NaN);
    end
end

function s = emptyTSCase()
    s.wrfExists = false;
    s.lesExists = false;
    s.tWRF = [];
    s.WS_WRF_ts = [];
    s.WD_WRF_ts = [];
    s.tLES = [];
    s.plotKeepLES = [];
    s.WS_LES_ts = [];
    s.WD_LES_ts = [];
    s.WS_LES_lag = [];
    s.WD_LES_lag = [];
    s.tBlock = [];
    s.TKE_LES_blk = [];
    s.tBlockShifted = [];
    s.keepShiftTKE = [];
    s.lagApplySec = NaN;
    s.lagWS = [];
end

function plotMergedTimeSeriesFigure(tsDir,figName,hgt,caseTitle,caseData,tsCase,tOBS,WS_OBS_ts,WD_OBS_ts,tObsBlock,TKE_OBS_blk,plotLagCorrectedLES)
    nCase = length(caseData);
    figure('Visible','off','Position',[100 100 1550 900]);

    ax1 = subplot(3,1,1);
    hList = [];
    legList = {};
    h = plot(tOBS/60,WS_OBS_ts,'k-'); hold on; hList(end+1)=h; legList{end+1}='OBS';
    for ic = 1:nCase
        if tsCase(ic).wrfExists
            spec = getLineSpec(ic,'wrf');
            h = plot(tsCase(ic).tWRF/60,tsCase(ic).WS_WRF_ts,spec); hList(end+1)=h; legList{end+1}=caseData(ic).cfg.wrfLabel;
        end
    end
    for ic = 1:nCase
        if tsCase(ic).lesExists
            spec = getLineSpec(ic,'les');
            h = plot(tsCase(ic).tLES(tsCase(ic).plotKeepLES)/60,tsCase(ic).WS_LES_ts(tsCase(ic).plotKeepLES),spec); hList(end+1)=h; legList{end+1}=caseData(ic).cfg.lesLabel;
        end
    end
    if plotLagCorrectedLES
        for ic = 1:nCase
            if tsCase(ic).lesExists
                spec = getLineSpec(ic,'corrTS');
                h = plot(tOBS/60,tsCase(ic).WS_LES_lag,spec); hList(end+1)=h; legList{end+1}=caseData(ic).cfg.corrLabel;
            end
        end
    end
    xlabel('time (min)'); ylabel('wind speed (m/s)');
    title(sprintf('Wind-speed fluctuation at %dm, %s',hgt,caseTitle));
    legend(hList,legList,'Location','EastOutside');
    grid on;

    ax2 = subplot(3,1,2);
    hList = [];
    legList = {};
    h = plot(tOBS/60,WD_OBS_ts,'k-'); hold on; hList(end+1)=h; legList{end+1}='OBS';
    for ic = 1:nCase
        if tsCase(ic).wrfExists
            spec = getLineSpec(ic,'wrf');
            h = plot(tsCase(ic).tWRF/60,tsCase(ic).WD_WRF_ts,spec); hList(end+1)=h; legList{end+1}=caseData(ic).cfg.wrfLabel;
        end
    end
    for ic = 1:nCase
        if tsCase(ic).lesExists
            spec = getLineSpec(ic,'les');
            h = plot(tsCase(ic).tLES(tsCase(ic).plotKeepLES)/60,tsCase(ic).WD_LES_ts(tsCase(ic).plotKeepLES),spec); hList(end+1)=h; legList{end+1}=caseData(ic).cfg.lesLabel;
        end
    end
    if plotLagCorrectedLES
        for ic = 1:nCase
            if tsCase(ic).lesExists
                spec = getLineSpec(ic,'corrTS');
                h = plot(tOBS/60,tsCase(ic).WD_LES_lag,spec); hList(end+1)=h; legList{end+1}=caseData(ic).cfg.corrLabel;
            end
        end
    end
    xlabel('time (min)'); ylabel('wind direction (deg)');
    title(sprintf('Wind-direction fluctuation at %dm, %s',hgt,caseTitle));
    legend(hList,legList,'Location','EastOutside');
    ylim([0 360]); grid on;

    ax3 = subplot(3,1,3);
    set(ax1,'Position',[0.08 0.71 0.62 0.22]);
    set(ax2,'Position',[0.08 0.40 0.62 0.22]);
    set(ax3,'Position',[0.08 0.09 0.62 0.22]);
    hList = [];
    legList = {};
    h = plot(tObsBlock/60,TKE_OBS_blk,'ko-'); hold on; hList(end+1)=h; legList{end+1}='OBS';
    for ic = 1:nCase
        if tsCase(ic).lesExists
            spec = getLineSpec(ic,'lesMarker');
            h = plot(tsCase(ic).tBlock/60,tsCase(ic).TKE_LES_blk,spec); hList(end+1)=h; legList{end+1}=caseData(ic).cfg.lesLabel;
        end
    end
    if plotLagCorrectedLES
        for ic = 1:nCase
            if tsCase(ic).lesExists
                spec = getLineSpec(ic,'corrMarker');
                h = plot(tsCase(ic).tBlockShifted(tsCase(ic).keepShiftTKE)/60,tsCase(ic).TKE_LES_blk(tsCase(ic).keepShiftTKE),spec); hList(end+1)=h; legList{end+1}=caseData(ic).cfg.corrLabel;
            end
        end
    end
    xlabel('time (min)'); ylabel('TKE (m^2/s^2)');
    title(sprintf('10-min TKE fluctuation at %dm, %s',hgt,caseTitle));
    legend(hList,legList,'Location','EastOutside');
    grid on;

    saveas(gcf,fullfile(tsDir,[figName '.png']));
    saveas(gcf,fullfile(tsDir,[figName '.fig']));
    close(gcf);
end

function models = buildProfileModelsForBlock(caseData,ib,z_exp,manualLagSec)
    models = [];
    for ic = 1:length(caseData)
        cfg = caseData(ic).cfg;
        W = caseData(ic).WRFData;
        L = caseData(ic).LESData;
        m.cfg = cfg;
        m.x = W.x;
        m.WRF = W.WRF_10(ib);
        m.hasLES = false;
        m.zLES = [];
        m.LES = [];
        m.zCorr = z_exp(:);
        edgeStart = (ib-1)*600;
        edgeEnd = ib*600;
        m.CORR = buildCorrectedLESProfileFromSets(z_exp,L.LES_10,L.validLES,L.lesBlockCenterRelSec,manualLagSec,edgeStart,edgeEnd);

        setIdx = find(L.profileObsBlock == ib,1,'first');
        if ~isempty(setIdx)
            ip = L.profileIdx(setIdx);
            m.hasLES = true;
            m.zLES = L.LES_10(ip).z;
            m.LES = L.LES_10(ip);
        end
        models = [models m]; %#ok<AGROW>
    end
end

function models = buildProfileModelsFor1h(caseData,z_exp,manualLagSec,targetDurationSec)
    models = [];
    for ic = 1:length(caseData)
        cfg = caseData(ic).cfg;
        W = caseData(ic).WRFData;
        L = caseData(ic).LESData;
        m.cfg = cfg;
        m.x = W.x;
        m.WRF = W.WRF_1h;
        m.hasLES = ~isempty(L.profileIdx);
        m.zLES = L.LES_1h.z;
        m.LES = L.LES_1h;
        m.zCorr = z_exp(:);
        m.CORR = buildCorrectedLESProfileFromSets(z_exp,L.LES_10,L.validLES,L.lesBlockCenterRelSec,manualLagSec,0,targetDurationSec);
        models = [models m]; %#ok<AGROW>
    end
end

function metricsRows = plotEightProfilesCorrMulti(tag,titleStr,profileDir,metricsRows,zObs,OBS,models,zFit,uFit,IFit,cap)
    nModel = length(models);

    % Metrics.
    for ic = 1:nModel
        cfg = models(ic).cfg;
        zWRF = models(ic).x;
        WRF = models(ic).WRF;
        WRF_WS_obs  = interp1(zWRF,WRF.WS,zObs,'linear',NaN);
        WRF_WD_obs  = interpDirection(zWRF,WRF.WD,zObs);
        WRF_TKE_obs = interp1(zWRF(1:length(WRF.TKE)),WRF.TKE,zObs,'linear',NaN);
        metricsRows = addMetric(metricsRows,tag,'profile_WS','wind speed',cfg.wrfLabel,WRF_WS_obs(:),OBS.WS(:),false);
        metricsRows = addMetric(metricsRows,tag,'profile_WD','wind direction',cfg.wrfLabel,WRF_WD_obs(:),OBS.WD(:),true);
        metricsRows = addMetric(metricsRows,tag,'profile_TKE','TKE',cfg.wrfLabel,WRF_TKE_obs(:),OBS.TKE(:),false);

        if models(ic).hasLES
            zLES = models(ic).zLES;
            LES = models(ic).LES;
            LES_WS_obs  = interp1(zLES,LES.WS,zObs,'linear',NaN);
            LES_WD_obs  = interpDirection(zLES,LES.WD,zObs);
            LES_TKE_obs = interp1(zLES,LES.TKE,zObs,'linear',NaN);
            LES_TI_obs  = interp1(zLES,LES.TI,zObs,'linear',NaN);
            metricsRows = addMetric(metricsRows,tag,'profile_WS','wind speed',cfg.lesLabel,LES_WS_obs(:),OBS.WS(:),false);
            metricsRows = addMetric(metricsRows,tag,'profile_TI','TI',cfg.lesLabel,LES_TI_obs(:),OBS.TI_mag(:),false);
            metricsRows = addMetric(metricsRows,tag,'profile_WD','wind direction',cfg.lesLabel,LES_WD_obs(:),OBS.WD(:),true);
            metricsRows = addMetric(metricsRows,tag,'profile_TKE','TKE',cfg.lesLabel,LES_TKE_obs(:),OBS.TKE(:),false);
        end

        CORR = models(ic).CORR;
        metricsRows = addMetric(metricsRows,tag,'profile_WS','wind speed',cfg.corrLabel,CORR.WS(:),OBS.WS(:),false);
        metricsRows = addMetric(metricsRows,tag,'profile_TI','TI',cfg.corrLabel,CORR.TI(:),OBS.TI_mag(:),false);
        metricsRows = addMetric(metricsRows,tag,'profile_WD','wind direction',cfg.corrLabel,CORR.WD(:),OBS.WD(:),true);
        metricsRows = addMetric(metricsRows,tag,'profile_TKE','TKE',cfg.corrLabel,CORR.TKE(:),OBS.TKE(:),false);
    end

    % ---------- figure 1: wind speed, 0-2000 m ----------
    figure('Visible','off','Position',[100 100 1250 900]);
    hList=[]; legList={};
    h=plot(OBS.WS,zObs,'ok'); hold on; hList(end+1)=h; legList{end+1}='OBS avg';
    h=drawHorizontalErrorBars(OBS.WS,zObs,OBS.WSstd,cap,'k-'); hList(end+1)=h; legList{end+1}='OBS std';
    h=plot(uFit,zFit,'-b'); hList(end+1)=h; legList{end+1}='fit';
    [hList,legList] = plotProfileModelLines(hList,legList,models,'WS','all');
    xlabel('wind speed (m/s)'); ylabel('Height (m)');
    title(['wind speed, ' titleStr]); legend(hList,legList,'Location','EastOutside');
    axis([0 30 0 2000]); grid on; saveCurrentFigure(profileDir,[tag '_01_WS_0_2000']);

    % ---------- figure 2: wind speed, 0-250 m ----------
    figure('Visible','off','Position',[100 100 1250 900]);
    hList=[]; legList={};
    h=plot(OBS.WS,zObs,'ok'); hold on; hList(end+1)=h; legList{end+1}='OBS avg';
    h=drawHorizontalErrorBars(OBS.WS,zObs,OBS.WSstd,cap,'k-'); hList(end+1)=h; legList{end+1}='OBS std';
    h=plot(uFit,zFit,'-b'); hList(end+1)=h; legList{end+1}='fit';
    [hList,legList] = plotProfileModelLines(hList,legList,models,'WS','all');
    xlabel('wind speed (m/s)'); ylabel('Height (m)');
    title(['wind speed, ' titleStr]); legend(hList,legList,'Location','EastOutside');
    axis([0 30 0 250]); grid on; saveCurrentFigure(profileDir,[tag '_02_WS_0_250']);

    % ---------- figure 3: TI, 0-2000 m ----------
    figure('Visible','off','Position',[100 100 1250 900]);
    hList=[]; legList={}; hold on;
    [hList,legList] = plotProfileModelLines(hList,legList,models,'TI','lescorr');
    h=plot(OBS.TI_mag,zObs,'ok'); hList(end+1)=h; legList{end+1}='OBS std(Umag)/mean(Umag)';
    h=plot(OBS.TI_comp,zObs,'-k'); hList(end+1)=h; legList{end+1}='OBS component TI';
    h=plot(IFit,zFit,'-b'); hList(end+1)=h; legList{end+1}='fit';
    xlabel('TI'); ylabel('Height (m)'); title(['TI, ' titleStr]); legend(hList,legList,'Location','EastOutside'); axis([0 2 0 2000]); grid on;
    saveCurrentFigure(profileDir,[tag '_03_TI_0_2000']);

    % ---------- figure 4: TI, 0-250 m ----------
    figure('Visible','off','Position',[100 100 1250 900]);
    hList=[]; legList={}; hold on;
    [hList,legList] = plotProfileModelLines(hList,legList,models,'TI','lescorr');
    h=plot(OBS.TI_mag,zObs,'ok'); hList(end+1)=h; legList{end+1}='OBS std(Umag)/mean(Umag)';
    h=plot(OBS.TI_comp,zObs,'-k'); hList(end+1)=h; legList{end+1}='OBS component TI';
    h=plot(IFit,zFit,'-b'); hList(end+1)=h; legList{end+1}='fit';
    xlabel('TI'); ylabel('Height (m)'); title(['TI, ' titleStr]); legend(hList,legList,'Location','EastOutside'); axis([0 2 0 250]); grid on;
    saveCurrentFigure(profileDir,[tag '_04_TI_0_250']);

    % ---------- figure 5: wind direction, 0-2000 m ----------
    figure('Visible','off','Position',[100 100 1250 900]);
    hList=[]; legList={}; hold on;
    [hList,legList] = plotProfileModelLines(hList,legList,models,'WD','all');
    h=plot(OBS.WD,zObs,'ok'); hList(end+1)=h; legList{end+1}='OBS avg';
    h=drawHorizontalErrorBars(OBS.WD,zObs,OBS.WDstd,cap,'k-'); hList(end+1)=h; legList{end+1}='OBS circ std';
    xlabel('wind direction (deg)'); ylabel('Height (m)'); title(['wind direction, ' titleStr]); legend(hList,legList,'Location','EastOutside'); axis([0 360 0 2000]); grid on;
    saveCurrentFigure(profileDir,[tag '_05_WD_0_2000']);

    % ---------- figure 6: TKE, 0-2000 m ----------
    figure('Visible','off','Position',[100 100 1250 900]);
    hList=[]; legList={}; hold on;
    [hList,legList] = plotProfileModelLines(hList,legList,models,'TKE','all');
    h=plot(OBS.TKE,zObs,'ok'); hList(end+1)=h; legList{end+1}='OBS';
    h=drawHorizontalErrorBars(OBS.TKE,zObs,OBS.TKEstd,cap,'k-'); hList(end+1)=h; legList{end+1}='OBS std';
    xlabel('TKE (m^2/s^2)'); ylabel('Height (m)'); title(['TKE, ' titleStr]); legend(hList,legList,'Location','EastOutside'); axis([0 10 0 2000]); grid on;
    saveCurrentFigure(profileDir,[tag '_06_TKE_0_2000']);

    % ---------- figure 7: TKE, 0-250 m ----------
    figure('Visible','off','Position',[100 100 1250 900]);
    hList=[]; legList={}; hold on;
    [hList,legList] = plotProfileModelLines(hList,legList,models,'TKE','all');
    h=plot(OBS.TKE,zObs,'ok'); hList(end+1)=h; legList{end+1}='OBS';
    h=drawHorizontalErrorBars(OBS.TKE,zObs,OBS.TKEstd,cap,'k-'); hList(end+1)=h; legList{end+1}='OBS std';
    xlabel('TKE (m^2/s^2)'); ylabel('Height (m)'); title(['TKE, ' titleStr]); legend(hList,legList,'Location','EastOutside'); axis([0 10 0 250]); grid on;
    saveCurrentFigure(profileDir,[tag '_07_TKE_0_250']);

    % ---------- figure 8: wind direction, 0-250 m ----------
    figure('Visible','off','Position',[100 100 1250 900]);
    hList=[]; legList={}; hold on;
    [hList,legList] = plotProfileModelLines(hList,legList,models,'WD','all');
    h=plot(OBS.WD,zObs,'ok'); hList(end+1)=h; legList{end+1}='OBS avg';
    h=drawHorizontalErrorBars(OBS.WD,zObs,OBS.WDstd,cap,'k-'); hList(end+1)=h; legList{end+1}='OBS circ std';
    xlabel('wind direction (deg)'); ylabel('Height (m)'); title(['wind direction, ' titleStr]); legend(hList,legList,'Location','EastOutside'); axis([0 360 0 250]); grid on;
    saveCurrentFigure(profileDir,[tag '_08_WD_0_250']);
end

function [hList,legList] = plotProfileModelLines(hList,legList,models,varName,mode)
    for ic = 1:length(models)
        cfg = models(ic).cfg;
        if strcmp(mode,'all')
            spec = getLineSpec(ic,'wrf');
            if strcmp(varName,'WS')
                h=plot(models(ic).WRF.WS,models(ic).x,spec);
            elseif strcmp(varName,'WD')
                h=plot(models(ic).WRF.WD,models(ic).x,spec);
            else
                zWRF = models(ic).x;
                h=plot(models(ic).WRF.TKE,zWRF(1:length(models(ic).WRF.TKE)),spec);
            end
            hList(end+1)=h; legList{end+1}=cfg.wrfLabel;
        end
        if models(ic).hasLES
            spec = getLineSpec(ic,'les');
            if strcmp(varName,'WS')
                h=plot(models(ic).LES.WS,models(ic).zLES,spec);
            elseif strcmp(varName,'WD')
                h=plot(models(ic).LES.WD,models(ic).zLES,spec);
            elseif strcmp(varName,'TI')
                h=plot(models(ic).LES.TI,models(ic).zLES,spec);
            else
                h=plot(models(ic).LES.TKE,models(ic).zLES,spec);
            end
            hList(end+1)=h; legList{end+1}=cfg.lesLabel;
        end
        spec = getLineSpec(ic,'corr');
        if strcmp(varName,'WS')
            h=plot(models(ic).CORR.WS,models(ic).zCorr,spec);
        elseif strcmp(varName,'WD')
            h=plot(models(ic).CORR.WD,models(ic).zCorr,spec);
        elseif strcmp(varName,'TI')
            h=plot(models(ic).CORR.TI,models(ic).zCorr,spec);
        else
            h=plot(models(ic).CORR.TKE,models(ic).zCorr,spec);
        end
        hList(end+1)=h; legList{end+1}=cfg.corrLabel;
    end
end

function spec = getLineSpec(ic,kind)
    if strcmp(kind,'wrf')
        if ic == 1, spec = '-g'; else spec = '--g'; end
    elseif strcmp(kind,'les')
        if ic == 1, spec = '-r'; else spec = '--r'; end
    elseif strcmp(kind,'corr')
        if ic == 1, spec = 'm--s'; else spec = 'c--s'; end
    elseif strcmp(kind,'corrTS')
        if ic == 1, spec = 'm--'; else spec = 'c--'; end
    elseif strcmp(kind,'lesMarker')
        if ic == 1, spec = 'ro-'; else spec = 'rs--'; end
    elseif strcmp(kind,'corrMarker')
        if ic == 1, spec = 'mo--'; else spec = 'cs--'; end
    else
        spec = '-k';
    end
end

function modelPairs = buildModelPairs(caseData)
    modelPairs = cell(length(caseData),3);
    for ic = 1:length(caseData)
        modelPairs{ic,1} = caseData(ic).cfg.lesLabel;
        modelPairs{ic,2} = caseData(ic).cfg.corrLabel;
        modelPairs{ic,3} = caseData(ic).cfg.tag;
    end
end

function writeMetricComparisonCSVMulti(filename,rows,modelPairs)
    headers = {'Case','Group','Figure','Variable','Metric','Before','After','AfterMinusBefore','ImprovementPercent'};
    out = {};
    keys = {};
    for i = 1:size(rows,1)
        for ip = 1:size(modelPairs,1)
            if strcmp(rows{i,4},modelPairs{ip,1})
                key = [num2str(ip) '|' rows{i,1} '|' rows{i,2} '|' rows{i,3}];
                keys{end+1} = key;
            end
        end
    end
    keys = uniqueStringCell(keys);

    for ik = 1:length(keys)
        parts = splitString(keys{ik},'|');
        ip = str2double(parts{1});
        g = parts{2}; f = parts{3}; vname = parts{4};
        ib = findMetricRow(rows,g,f,vname,modelPairs{ip,1});
        ia = findMetricRow(rows,g,f,vname,modelPairs{ip,2});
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
            out(end+1,:) = {modelPairs{ip,3},g,f,vname,metricNames{m},before,after,delta,imp};
        end
    end
    writeMetricsCSV(filename,headers,out);
end

function plotProfileBeforeAfterByGroupMulti(outFolder,rows,modelPairs)
    figNames = {'profile_WS','profile_TI','profile_WD','profile_TKE'};
    variables = {'wind speed','TI','wind direction','TKE'};
    varTags = {'profile_wind_speed','profile_TI','profile_wind_direction','profile_TKE'};
    yLabelsMAE  = {'MAE (m/s)','MAE','MAE (deg)','MAE (m^2/s^2)'};
    yLabelsRMSE = {'RMSE (m/s)','RMSE','RMSE (deg)','RMSE (m^2/s^2)'};

    for iv = 1:length(variables)
        figName = figNames{iv};
        vname = variables{iv};
        groups = collectMetricGroupsMulti(rows,figName,vname,modelPairs);
        if isempty(groups), continue; end
        nGroup = length(groups);
        x = 1:nGroup;
        labels = cell(1,nGroup);
        for ig = 1:nGroup
            labels{ig} = shortProfileGroupLabel(groups{ig});
        end

        nPair = size(modelPairs,1);
        maeBefore=nan(nPair,nGroup); maeAfter=nan(nPair,nGroup);
        rmseBefore=nan(nPair,nGroup); rmseAfter=nan(nPair,nGroup);
        rBefore=nan(nPair,nGroup); rAfter=nan(nPair,nGroup);

        for ip = 1:nPair
            for ig = 1:nGroup
                ib = findMetricRow(rows,groups{ig},figName,vname,modelPairs{ip,1});
                ia = findMetricRow(rows,groups{ig},figName,vname,modelPairs{ip,2});
                if ib < 1 || ia < 1, continue; end
                maeBefore(ip,ig)=rows{ib,5}; maeAfter(ip,ig)=rows{ia,5};
                rmseBefore(ip,ig)=rows{ib,7}; rmseAfter(ip,ig)=rows{ia,7};
                rBefore(ip,ig)=rows{ib,8}; rAfter(ip,ig)=rows{ia,8};
            end
        end

        figure('Visible','off','Position',[100 100 1250 850]);
        subplot(2,2,1); hold on;
        for ip = 1:nPair
            plot(x,maeBefore(ip,:),getMetricSpec(ip,'before'),'LineWidth',1.2);
            plot(x,maeAfter(ip,:),getMetricSpec(ip,'after'),'LineWidth',1.2);
        end
        set(gca,'XTick',x,'XTickLabel',labels); xlabel('Profile group'); ylabel(yLabelsMAE{iv});
        title([vname ' profile MAE before/after lag correction']); legend(metricLegend(modelPairs),'Location','best'); grid on;

        subplot(2,2,2); hold on;
        for ip = 1:nPair
            plot(x,rmseBefore(ip,:),getMetricSpec(ip,'before'),'LineWidth',1.2);
            plot(x,rmseAfter(ip,:),getMetricSpec(ip,'after'),'LineWidth',1.2);
        end
        set(gca,'XTick',x,'XTickLabel',labels); xlabel('Profile group'); ylabel(yLabelsRMSE{iv});
        title([vname ' profile RMSE before/after lag correction']); legend(metricLegend(modelPairs),'Location','best'); grid on;

        subplot(2,2,3);
        bar(x,safeImprovementPercent(maeBefore,maeAfter)');
        set(gca,'XTick',x,'XTickLabel',labels); xlabel('Profile group'); ylabel('MAE improvement (%)');
        title('Positive means MAE is reduced'); legend(modelPairs(:,3),'Location','best'); grid on;

        subplot(2,2,4);
        bar(x,safeImprovementPercent(rmseBefore,rmseAfter)');
        set(gca,'XTick',x,'XTickLabel',labels); xlabel('Profile group'); ylabel('RMSE improvement (%)');
        title('Positive means RMSE is reduced'); legend(modelPairs(:,3),'Location','best'); grid on;

        saveas(gcf,fullfile(outFolder,[varTags{iv} '_before_after_by_profile_group.png']));
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_before_after_by_profile_group.fig']));
        close(gcf);

        figure('Visible','off','Position',[100 100 950 500]); hold on;
        for ip = 1:nPair
            plot(x,rBefore(ip,:),getMetricSpec(ip,'before'),'LineWidth',1.2);
            plot(x,rAfter(ip,:),getMetricSpec(ip,'after'),'LineWidth',1.2);
        end
        set(gca,'XTick',x,'XTickLabel',labels); xlabel('Profile group'); ylabel('R or circular agreement');
        title([vname ' profile R before/after lag correction']); legend(metricLegend(modelPairs),'Location','best'); grid on;
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_before_after_by_profile_group.png']));
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_before_after_by_profile_group.fig']));
        close(gcf);

        figure('Visible','off','Position',[100 100 950 500]);
        bar(x,(rAfter-rBefore)');
        set(gca,'XTick',x,'XTickLabel',labels); xlabel('Profile group'); ylabel('After - Before');
        title([vname ' profile R change after lag correction']); legend(modelPairs(:,3),'Location','best'); grid on;
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_change_by_profile_group.png']));
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_change_by_profile_group.fig']));
        close(gcf);
    end
end

function plotTimeSeriesBeforeAfterByHeightMulti(outFolder,rows,z_exp,modelPairs)
    variables = {'wind speed','wind direction','TKE 10min'};
    varTags   = {'wind_speed','wind_direction','TKE_10min'};
    yLabelsMAE  = {'MAE (m/s)','MAE (deg)','MAE (m^2/s^2)'};
    yLabelsRMSE = {'RMSE (m/s)','RMSE (deg)','RMSE (m^2/s^2)'};
    heights = z_exp(:);
    nPair = size(modelPairs,1);

    for iv = 1:length(variables)
        vname = variables{iv};
        maeBefore=nan(nPair,length(heights)); maeAfter=nan(nPair,length(heights));
        rmseBefore=nan(nPair,length(heights)); rmseAfter=nan(nPair,length(heights));
        rBefore=nan(nPair,length(heights)); rAfter=nan(nPair,length(heights));

        for ip = 1:nPair
            for ih = 1:length(heights)
                hgt = heights(ih);
                groupName = sprintf('%dm',hgt);
                figName = sprintf('height_%03dm_time_series',hgt);
                ib = findMetricRow(rows,groupName,figName,vname,modelPairs{ip,1});
                ia = findMetricRow(rows,groupName,figName,vname,modelPairs{ip,2});
                if ib < 1 || ia < 1, continue; end
                maeBefore(ip,ih)=rows{ib,5}; maeAfter(ip,ih)=rows{ia,5};
                rmseBefore(ip,ih)=rows{ib,7}; rmseAfter(ip,ih)=rows{ia,7};
                rBefore(ip,ih)=rows{ib,8}; rAfter(ip,ih)=rows{ia,8};
            end
        end

        figure('Visible','off','Position',[100 100 1200 850]);
        subplot(2,2,1); hold on;
        for ip = 1:nPair
            plot(heights,maeBefore(ip,:),getMetricSpec(ip,'before'),'LineWidth',1.2);
            plot(heights,maeAfter(ip,:),getMetricSpec(ip,'after'),'LineWidth',1.2);
        end
        xlabel('Height (m)'); ylabel(yLabelsMAE{iv}); title([vname ' MAE before/after lag correction']);
        legend(metricLegend(modelPairs),'Location','best'); grid on;

        subplot(2,2,2); hold on;
        for ip = 1:nPair
            plot(heights,rmseBefore(ip,:),getMetricSpec(ip,'before'),'LineWidth',1.2);
            plot(heights,rmseAfter(ip,:),getMetricSpec(ip,'after'),'LineWidth',1.2);
        end
        xlabel('Height (m)'); ylabel(yLabelsRMSE{iv}); title([vname ' RMSE before/after lag correction']);
        legend(metricLegend(modelPairs),'Location','best'); grid on;

        subplot(2,2,3);
        bar(heights,safeImprovementPercent(maeBefore,maeAfter)');
        xlabel('Height (m)'); ylabel('MAE improvement (%)'); title('Positive means MAE is reduced');
        legend(modelPairs(:,3),'Location','best'); grid on;

        subplot(2,2,4);
        bar(heights,safeImprovementPercent(rmseBefore,rmseAfter)');
        xlabel('Height (m)'); ylabel('RMSE improvement (%)'); title('Positive means RMSE is reduced');
        legend(modelPairs(:,3),'Location','best'); grid on;

        saveas(gcf,fullfile(outFolder,[varTags{iv} '_before_after_by_height.png']));
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_before_after_by_height.fig']));
        close(gcf);

        figure('Visible','off','Position',[100 100 900 500]); hold on;
        for ip = 1:nPair
            plot(heights,rBefore(ip,:),getMetricSpec(ip,'before'),'LineWidth',1.2);
            plot(heights,rAfter(ip,:),getMetricSpec(ip,'after'),'LineWidth',1.2);
        end
        xlabel('Height (m)'); ylabel('R or circular agreement'); title([vname ' R before/after lag correction']);
        legend(metricLegend(modelPairs),'Location','best'); grid on;
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_before_after_by_height.png']));
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_before_after_by_height.fig']));
        close(gcf);

        figure('Visible','off','Position',[100 100 900 500]);
        bar(heights,(rAfter-rBefore)');
        xlabel('Height (m)'); ylabel('After - Before'); title([vname ' R change after lag correction']);
        legend(modelPairs(:,3),'Location','best'); grid on;
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_change_by_height.png']));
        saveas(gcf,fullfile(outFolder,[varTags{iv} '_R_change_by_height.fig']));
        close(gcf);
    end
end

function groups = collectMetricGroupsMulti(rows,figName,vname,modelPairs)
    groups = {};
    for i = 1:size(rows,1)
        if strcmp(rows{i,2},figName) && strcmp(rows{i,3},vname)
            for ip = 1:size(modelPairs,1)
                if strcmp(rows{i,4},modelPairs{ip,1})
                    g = rows{i,1};
                    if ~cellContainsString(groups,g)
                        groups{end+1} = g;
                    end
                end
            end
        end
    end
end

function legends = metricLegend(modelPairs)
    legends = {};
    for ip = 1:size(modelPairs,1)
        legends{end+1} = [modelPairs{ip,3} ' before'];
        legends{end+1} = [modelPairs{ip,3} ' after'];
    end
end

function spec = getMetricSpec(ip,when)
    if ip == 1
        if strcmp(when,'before'), spec='ro-'; else spec='mo--'; end
    else
        if strcmp(when,'before'), spec='bs-'; else spec='cs--'; end
    end
end

function out = uniqueStringCell(in)
    out = {};
    for i = 1:length(in)
        if ~cellContainsString(out,in{i})
            out{end+1} = in{i};
        end
    end
end

function rows = calcTKERatioDiagnosticMulti(diagHeight,zObs,OBS,caseData,manualLagSec,targetDurationSec)
    rows = {};
    rows(end+1,:) = {'Case','Height_m','OBS_TKE','WRF_TKE','CFD_TKE','CFD_shifted_TKE', ...
                     'CFD_over_OBS','CFD_shifted_over_OBS','CFD_over_WRF','CFD_shifted_over_WRF'};
    obsTKE = interp1(zObs,OBS.TKE,diagHeight,'linear',NaN);
    for ic = 1:length(caseData)
        cfg = caseData(ic).cfg;
        W = caseData(ic).WRFData;
        L = caseData(ic).LESData;
        CORR = buildCorrectedLESProfileFromSets(zObs,L.LES_10,L.validLES,L.lesBlockCenterRelSec,manualLagSec,0,targetDurationSec);
        wrfTKE = interp1(W.x(1:length(W.WRF_1h.TKE)),W.WRF_1h.TKE,diagHeight,'linear',NaN);
        cfdTKE = interp1(L.LES_1h.z,L.LES_1h.TKE,diagHeight,'linear',NaN);
        cfdShiftTKE = interp1(CORR.z,CORR.TKE,diagHeight,'linear',NaN);
        rows(end+1,:) = {cfg.tag,diagHeight,obsTKE,wrfTKE,cfdTKE,cfdShiftTKE, ...
                         safeRatio(cfdTKE,obsTKE),safeRatio(cfdShiftTKE,obsTKE), ...
                         safeRatio(cfdTKE,wrfTKE),safeRatio(cfdShiftTKE,wrfTKE)};
    end
end

function printTKERatioDiagnosticMulti(rows)
    if size(rows,1) < 2, return; end
    fprintf('\nTKE ratio diagnostic at %.0f m, 1h profile:\n',rows{2,2});
    for i = 2:size(rows,1)
        v = rows(i,:);
        fprintf('  %s:\n',v{1});
        fprintf('    OBS TKE           = %.6g\n',v{3});
        fprintf('    WRF TKE           = %.6g\n',v{4});
        fprintf('    CFD/LES TKE       = %.6g\n',v{5});
        fprintf('    CFD/LES shifted   = %.6g\n',v{6});
        fprintf('    CFD/LES / OBS         = %.6g\n',v{7});
        fprintf('    CFD/LES shifted / OBS = %.6g\n',v{8});
        fprintf('    CFD/LES / WRF         = %.6g\n',v{9});
        fprintf('    CFD/LES shifted / WRF = %.6g\n',v{10});
    end
end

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
    CORR.WS = nan(nz,1);
    CORR.WD = nan(nz,1);
    CORR.TI = nan(nz,1);
    CORR.TKE = nan(nz,1);

    if sum(idx) < 1
        return;
    end

    useIdx = find(idx);
    WSmat = nan(nz,length(useIdx));
    WDmat = nan(nz,length(useIdx));
    TImat = nan(nz,length(useIdx));
    TKEmat = nan(nz,length(useIdx));

    for kk = 1:length(useIdx)
        ip = useIdx(kk);
        WSmat(:,kk) = interp1(LES_10(ip).z,LES_10(ip).WS,zObs,'linear',NaN)';
        WDmat(:,kk) = interpDirection(LES_10(ip).z,LES_10(ip).WD,zObs)';
        TImat(:,kk) = interp1(LES_10(ip).z,LES_10(ip).TI,zObs,'linear',NaN)';
        TKEmat(:,kk) = interp1(LES_10(ip).z,LES_10(ip).TKE,zObs,'linear',NaN)';
    end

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
