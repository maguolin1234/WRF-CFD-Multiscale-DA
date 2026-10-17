%% ===============================================================
%  Yushe 2022-12-22 (BJT 展示)
%  5x10min (15:10~16:00) + 平均(15:20~16:00)
%  模型：WRF(全层) + CFD(全层，按 sets/11980...14400 读取 U/R)
%  观测：Excel 12 个高度 (风速/风向/ustd/vstd)
%  指标：风速/风向/TKE/TI 的廓线 + 误差（MBE/MAE/RMSE/R）
%  插值：统一使用 interp1(..., 'linear', 'extrap')
%% ===============================================================
close all; clear; clc;

%% ------------------- 路径 -------------------
% —— WRF（UTC 存储，行=时间，列1=时间，余下列=各层）
wrfU   = 'C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data_new\last\t001.d04.UU';
wrfV   = 'C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data_new\last\t001.d04.VV';
wrfW   = 'C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data_new\last\t001.d04.WW';
wrfZ   = 'C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data_new\last\zz.txt';
wrfHgt = 'C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\hgt.txt';

% —— 读取的 WRF TKE（按层剖面）
tkeFile = 'C:\PAPER2_DATA\tian\shujuchuli\GW\yushe\yushe_nudging\data_new\last\tke2.txt';

% —— CFD（5 个 10min 段，各段一个 sets 目录；读取全高 U/R 的 10min 均值）
cfd_sets = {'5381'};  % 仅 1190  
cfd_root = 'C:\PAPER2_DATA\2022.3\paper\中微尺度耦合_资料同化\tu\tu07\15_16\Case3B2\sets';

% —— 观测（BJT，10min）
obsXLS = 'C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx';
sheet  = '山西榆社20221222';

%% ------------------- 常量/时间窗 -------------------
rows_per_hour  = 7500;
rows_per_10min = rows_per_hour/6;   % 1250
bins_per_day   = 144;

% 5 个 10min 的 bin 序号：15:10 → 62，…，15:50 → 66
bins_5  = 92:96;          % 5 段
bins_avg= 93:96;          % 15:20–16:00 平均（4 段）
labels5 = {'15:10-15:20','15:20-15:30','15:30-15:40','15:40-15:50','15:50-16:00'};

%% ===============================================================
%% 1) 读 WRF & 预处理（全层）
%% ===============================================================
U_all = load(wrfU); V_all = load(wrfV); W_all = load(wrfW);
Z_all = load(wrfZ); HGT = load(wrfHgt);
H_wrf = Z_all - HGT;                 % 地形抬升后高度（与列对应）

% 截取 24h（保守写法）
wrf_start_row = 23*rows_per_hour + 1;
wrf_rows_day  = 24*rows_per_hour;
wrf_end_row   = wrf_start_row + wrf_rows_day - 1;
wrf_start_row = max(1, wrf_start_row);
wrf_end_row   = min(size(U_all,1), wrf_end_row);

U_cut = U_all(wrf_start_row:wrf_end_row, 2:end);   % 去掉首列时间
V_cut = V_all(wrf_start_row:wrf_end_row, 2:end);
W_cut = W_all(wrf_start_row:wrf_end_row, 2:end);

[nrow, nlev] = size(U_cut);
nbin = min(bins_per_day, floor(nrow/rows_per_10min));

% 逐 10min：U/V/W 均值（忽略 NaN）
Umean10 = nan(bins_per_day, nlev);
Vmean10 = nan(bins_per_day, nlev);
Wmean10 = nan(bins_per_day, nlev);

for b = 1:nbin
    i1 = (b-1)*rows_per_10min + 1;
    i2 = b*rows_per_10min;

    Ub = U_cut(i1:i2, :);
    Vb = V_cut(i1:i2, :);
    Wb = W_cut(i1:i2, :);

    m = ~isnan(Ub); c=sum(m,1); Ub(~m)=0; Umean10(b,:) = sum(Ub,1)./max(c,1); Umean10(b,c==0)=NaN;
    m = ~isnan(Vb); c=sum(m,1); Vb(~m)=0; Vmean10(b,:) = sum(Vb,1)./max(c,1); Vmean10(b,c==0)=NaN;
    m = ~isnan(Wb); c=sum(m,1); Wb(~m)=0; Wmean10(b,:) = sum(Wb,1)./max(c,1); Wmean10(b,c==0)=NaN;
end

% 风速/风向（逐 10min）
Umag_wrf_10 = hypot(Umean10, Vmean10);
DIR_wrf_10  = mod(270 - atan2(Vmean10, Umean10)*180/pi, 360);
DIR_wrf_10s = DIR_wrf_10 - sign(DIR_wrf_10-180).*180;   % “偏移180°”

% ====== 用 data_tke 作为 WRF 的 TKE，并据此计算 TI ======
data_tke = load(tkeFile);           % 读入 WRF 的 TKE 剖面（1×nlev 或 nlev×1）
tke_prof = data_tke(:).';           % 转成行向量
if numel(tke_prof) ~= nlev
    xi = linspace(0,1,numel(tke_prof));
    xo = linspace(0,1,nlev);
    tke_prof = interp1(xi, tke_prof, xo, 'linear', 'extrap');
end
TKE_wrf_10 = repmat(tke_prof, bins_per_day, 1);      % [bins x nlev]，各 10min 相同
TI_wrf_10  = sqrt(2*TKE_wrf_10/3) ./ max(Umag_wrf_10, eps);

%% ===============================================================
%% 2) 读 CFD（5 段，全层）并计算 U、DIR、TKE、TI（基于雷诺应力）
%% ===============================================================
%% 2) 读 CFD（仅 1 段：1190）并计算 U、DIR、TKE、TI（基于雷诺应力）
%% ===============================================================
sid   = cfd_sets{1};
fileU = fullfile(cfd_root, sid, 'radir_U_UMean.csv');
fileR = fullfile(cfd_root, sid, 'radir_RMean_uuMean_uuRTotal.csv');

Uc = csvread(fileU, 1, 0);
Rc = csvread(fileR, 1, 0);

% 高度（相对地面）
z0    = Uc(1,1);
H_cfd = Uc(:,1) - z0;

ux = Uc(:,5);
vy = Uc(:,6);
% wz = Uc(:,7);  % 如需要可启用
Umag = hypot(ux, vy);
DIR  = mod(270 - atan2(vy, ux)*180/pi, 360);
DIRs = DIR - sign(DIR - 180).*180;

% R 文件中：uuR/vvR/wwR 总量列（14/17/19）
uuR = Rc(:,14);
vvR = Rc(:,17);
wwR = Rc(:,19);

TKE = 0.5*(uuR + vvR + wwR);
TI  = sqrt((uuR + vvR + wwR) ./ max(Umag.^2, eps) / 3);

% 存为单一 CFD 数据集
CFD1.H    = H_cfd;
CFD1.Umag = Umag;
CFD1.DIRs = DIRs;
CFD1.TKE  = TKE;
CFD1.TI   = TI;

% “平均 CFD（15:20–16:00）” 直接等于这一个 10min CFD
CFD_avg   = CFD1;


%% ===============================================================
%% 3) 观测（12 高度，10min）
%% ===============================================================
% 风速（U）与标准差
u40  = xlsread(obsXLS, sheet, 'H2:H145');   ustd40 = xlsread(obsXLS, sheet, 'I2:I145');
u44  = xlsread(obsXLS, sheet, 'R2:R145');   ustd44 = xlsread(obsXLS, sheet, 'S2:S145');
u47  = xlsread(obsXLS, sheet, 'AB2:AB145'); ustd47 = xlsread(obsXLS, sheet, 'AC2:AC145');
u58  = xlsread(obsXLS, sheet, 'AL2:AL145'); ustd58 = xlsread(obsXLS, sheet, 'AM2:AM145');
u61  = xlsread(obsXLS, sheet, 'AV2:AV145'); ustd61 = xlsread(obsXLS, sheet, 'AW2:AW145');
u73  = xlsread(obsXLS, sheet, 'BF2:BF145'); ustd73 = xlsread(obsXLS, sheet, 'BG2:BG145');
u91  = xlsread(obsXLS, sheet, 'BP2:BP145'); ustd91 = xlsread(obsXLS, sheet, 'BQ2:BQ145');
u101 = xlsread(obsXLS, sheet, 'BZ2:BZ145'); ustd101= xlsread(obsXLS, sheet, 'CA2:CA145');
u113 = xlsread(obsXLS, sheet, 'CJ2:CJ145'); ustd113= xlsread(obsXLS, sheet, 'CK2:CK145');
u121 = xlsread(obsXLS, sheet, 'CT2:CT145'); ustd121= xlsread(obsXLS, sheet, 'CU2:CU145');
u135 = xlsread(obsXLS, sheet, 'DD2:DD145'); ustd135= xlsread(obsXLS, sheet, 'DE2:DE145');
u143 = xlsread(obsXLS, sheet, 'DN2:DN145'); ustd143= xlsread(obsXLS, sheet, 'DO2:DO145');

% 风向（度）
dir40  = xlsread(obsXLS, sheet, 'L2:L145');
dir44  = xlsread(obsXLS, sheet, 'V2:V145');
dir47  = xlsread(obsXLS, sheet, 'AF2:AF145');
dir58  = xlsread(obsXLS, sheet, 'AP2:AP145');
dir61  = xlsread(obsXLS, sheet, 'AZ2:AZ145');
dir73  = xlsread(obsXLS, sheet, 'BJ2:BJ145');
dir91  = xlsread(obsXLS, sheet, 'BT2:BT145');
dir101 = xlsread(obsXLS, sheet, 'CD2:CD145');
dir113 = xlsread(obsXLS, sheet, 'CN2:CN145');
dir121 = xlsread(obsXLS, sheet, 'CX2:CX145');
dir135 = xlsread(obsXLS, sheet, 'DH2:DH145');
dir143 = xlsread(obsXLS, sheet, 'DR2:DR145');

% v 分量 std（用于 TI/TKE 近似）
vstd40  = xlsread(obsXLS, sheet, 'N2:N145');
vstd44  = xlsread(obsXLS, sheet, 'X2:X145');
vstd47  = xlsread(obsXLS, sheet, 'AH2:AH145');
vstd58  = xlsread(obsXLS, sheet, 'AR2:AR145');
vstd61  = xlsread(obsXLS, sheet, 'BB2:BB145');
vstd73  = xlsread(obsXLS, sheet, 'BL2:BL145');
vstd91  = xlsread(obsXLS, sheet, 'BV2:BV145');
vstd101 = xlsread(obsXLS, sheet, 'CF2:CF145');
vstd113 = xlsread(obsXLS, sheet, 'CP2:CP145');
vstd121 = xlsread(obsXLS, sheet, 'CZ2:CZ145');
vstd135 = xlsread(obsXLS, sheet, 'DJ2:DJ145');
vstd143 = xlsread(obsXLS, sheet, 'DT2:DT145');

% 组装（行=时间 144，列=高度 12）
U_obs    = [u40 u44 u47 u58 u61 u73 u91 u101 u113 u121 u135 u143];
Ustd_obs = [ustd40 ustd44 ustd47 ustd58 ustd61 ustd73 ustd91 ustd101 ustd113 ustd121 ustd135 ustd143];
Vstd_obs = [vstd40 vstd44 vstd47 vstd58 vstd61 vstd73 vstd91 vstd101 vstd113 vstd121 vstd135 vstd143];
DIR_obs  = [dir40 dir44 dir47 dir58 dir61 dir73 dir91 dir101 dir113 dir121 dir135 dir143];
DIR_obs_s= DIR_obs - sign(DIR_obs-180).*180;

% 观测高度（m）
z_obs = [40 44 47 58 61 73 91 101 113 121 135 143]';

%% ===============================================================
%% 4) 提取 5 段与平均；插值到 Obs 高度；统计误差；绘图 + 导出原始未插值
%% ===============================================================
% 容器（每段一行，列为 [MBE MAE RMSE R]）
% 容器（每段一行，列为 [MBE MAE RMSE R R2 COR]）
E_ws_wrf = nan(5,6);  E_ws_cfd = nan(5,6);
E_wd_wrf = nan(5,6);  E_wd_cfd = nan(5,6);
E_tke_wrf= nan(5,6);  E_tke_cfd= nan(5,6);
E_ti_wrf = nan(5,6);  E_ti_cfd = nan(5,6);


% —— 绘图样式
c1 = [0.85 0.1 0.1];   % WRF
c2 = [0.1  0.6 0.1];   % CFD
mk = 'ok';             % Obs
labels_fig = {'BJT 15:10-15:20','BJT 15:20-15:30','BJT 15:30-15:40','BJT 15:40-15:50','BJT 15:50-16:00'};

% ====== 未插值原始剖线（为便于查看 & 导出） ======
WRF_Umag_raw = nan(nlev,5);
WRF_DIRs_raw = nan(nlev,5);
WRF_TKE_raw  = nan(nlev,5);
WRF_TI_raw   = nan(nlev,5);

ncfd = numel(H_cfd);
CFD_Umag_raw = nan(ncfd,1);
CFD_DIRs_raw = nan(ncfd,1);
CFD_TKE_raw  = nan(ncfd,1);
CFD_TI_raw   = nan(ncfd,1);

% 仅 1 段 CFD：在循环外一次性保存
CFD_Umag_raw(:,1) = CFD1.Umag;
CFD_DIRs_raw(:,1) = CFD1.DIRs;
CFD_TKE_raw(:,1)  = CFD1.TKE;
CFD_TI_raw(:,1)   = CFD1.TI;


OBS_U_raw    = nan(numel(z_obs),5);
OBS_DIRs_raw = nan(numel(z_obs),5);
OBS_TKE_raw  = nan(numel(z_obs),5);
OBS_TI_raw   = nan(numel(z_obs),5);
OBS_Ustd_raw = nan(numel(z_obs), 5);   % 新增：观测风速标准差（未插值、12高×5段）
for idx = 1:5
    b = bins_5(idx);

    % ---------- WRF：第 b 个 10min（未插值原始） ----------
    um_wrf    = Umag_wrf_10(b,:).';
    dir_wrf_s = DIR_wrf_10s(b,:).';
    tke_wrf   = TKE_wrf_10(b,:).';
    ti_wrf    = sqrt(2*tke_wrf/3) ./ max(um_wrf, eps);

    % 保存未插值（工作区可直接查看）
    WRF_Umag_raw(:,idx) = um_wrf;
    WRF_DIRs_raw(:,idx) = dir_wrf_s;
    WRF_TKE_raw(:,idx)  = tke_wrf;
    WRF_TI_raw(:,idx)   = ti_wrf;

     

    % ---------- Obs：第 b 个 10min（未插值原始） ----------
    uo   = U_obs(b,:).';
    d_o  = DIR_obs_s(b,:).';
    ustd = Ustd_obs(b,:).';
    vstd = Vstd_obs(b,:).';

    tke_o = 0.5*(ustd.^2 + vstd.^2);
    ti_o  = sqrt( (ustd.^2 + vstd.^2) ./ max(uo.^2,eps) / 3 );

    OBS_U_raw(:,idx)    = uo;
    OBS_DIRs_raw(:,idx) = d_o;
    OBS_TKE_raw(:,idx)  = tke_o;
    OBS_TI_raw(:,idx)   = ti_o;
    OBS_Ustd_raw(:,idx) = ustd;   % ← 新增：保存每10min的风速标准差
    % ---------- 插值到 Obs 高度，用于误差和绘图 ----------
    um_wrf_i   = interp1(H_wrf(:), um_wrf,    z_obs, 'linear', 'extrap');
    dir_wrf_i  = interp1(H_wrf(:), dir_wrf_s, z_obs, 'linear', 'extrap');
    tke_wrf_i  = interp1(H_wrf(:), tke_wrf,   z_obs, 'linear', 'extrap');
    ti_wrf_i   = interp1(H_wrf(:), ti_wrf,    z_obs, 'linear', 'extrap');

    um_cfd_i  = interp1(CFD1.H, CFD1.Umag, z_obs, 'linear', 'extrap');
    dir_cfd_i = interp1(CFD1.H, CFD1.DIRs, z_obs, 'linear', 'extrap');
    tke_cfd_i = interp1(CFD1.H, CFD1.TKE,  z_obs, 'linear', 'extrap');
    ti_cfd_i  = interp1(CFD1.H, CFD1.TI,   z_obs, 'linear', 'extrap');


    % ---------- 误差（用 calcE；不新增函数，显式解析） ----------
    % === 统一填充 [MBE MAE RMSE R R2 COR] 六列（显式解析+兜底） ===
    % 风速（WRF）
    x = um_wrf_i; y = uo; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); vec = nan(1,6);
    % === 统一填充 [MBE MAE RMSE R R2 COR] 六列（显式解析+兜底） ===
% 先把数值返回的可能性扩到 6 列
if isnumeric(t)
    tt = t(:).';
else
    tt = [];
end
if ~isempty(tt)
    vec(1:min(6,numel(tt))) = tt(1:min(6,numel(tt)));
end

dx = x(m) - y(m);  % 误差向量
% 预计算一个 R 的兜底
Rtmp = NaN;
if nnz(m) >= 2
    C = corrcoef(x(m), y(m));
    if size(C,1) >= 2 && ~isnan(C(1,2)), Rtmp = C(1,2); end
end

% --- 列1: MBE ---
if isnan(vec(1))
    if isstruct(t)
        if isfield(t,'MBE'),  vec(1)=t.MBE;
        elseif isfield(t,'mbe'),  vec(1)=t.mbe;
        elseif isfield(t,'Bias'), vec(1)=t.Bias;
        elseif isfield(t,'bias'), vec(1)=t.bias;
        else, vec(1)=mean(dx,'omitnan');
        end
    else
        vec(1)=mean(dx,'omitnan');
    end
end

% --- 列2: MAE ---
if isnan(vec(2))
    if isstruct(t) && isfield(t,'MAE'), vec(2)=t.MAE;
    elseif isstruct(t) && isfield(t,'mae'), vec(2)=t.mae;
    else, vec(2)=mean(abs(dx),'omitnan');
    end
end

% --- 列3: RMSE ---
if isnan(vec(3))
    if isstruct(t) && isfield(t,'RMSE'), vec(3)=t.RMSE;
    elseif isstruct(t) && isfield(t,'rmse'), vec(3)=t.rmse;
    else, vec(3)=sqrt(mean(dx.^2,'omitnan'));
    end
end

% --- 列4: R ---
if isnan(vec(4))
    if isstruct(t)
        if     isfield(t,'R'),    vec(4)=t.R;
        elseif isfield(t,'r'),    vec(4)=t.r;
        elseif isfield(t,'Corr'), vec(4)=t.Corr;
        elseif isfield(t,'corr'), vec(4)=t.corr;
        elseif ~isnan(Rtmp),      vec(4)=Rtmp;
        end
    elseif ~isnan(Rtmp)
        vec(4)=Rtmp;
    end
end

% --- 列5: R2 ---
if isnan(vec(5))
    if isstruct(t)
        if     isfield(t,'R2'), vec(5)=t.R2;
        elseif isfield(t,'r2'), vec(5)=t.r2;
        elseif ~isnan(vec(4)),  vec(5)=vec(4).^2;
        elseif ~isnan(Rtmp),    vec(5)=Rtmp.^2;
        end
    else
        if ~isnan(vec(4)), vec(5)=vec(4).^2; elseif ~isnan(Rtmp), vec(5)=Rtmp.^2; end
    end
end

% --- 列6: COR（与 R 取同值，若无单独 COR 返回）---
if isnan(vec(6))
    if isstruct(t)
        if     isfield(t,'COR'),  vec(6)=t.COR;
        elseif isfield(t,'Corr'), vec(6)=t.Corr;
        elseif isfield(t,'r'),    vec(6)=t.r;
        elseif ~isnan(vec(4)),    vec(6)=vec(4);
        elseif ~isnan(Rtmp),      vec(6)=Rtmp;
        end
    else
        if ~isnan(vec(4)), vec(6)=vec(4); elseif ~isnan(Rtmp), vec(6)=Rtmp; end
    end
end
% === 六列保证都尽力填完 ===

    E_ws_wrf(idx,:) = vec;

    % 风速（CFD）
    x = um_cfd_i; y = uo; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); vec = nan(1,6);
    % === 统一填充 [MBE MAE RMSE R R2 COR] 六列（显式解析+兜底） ===
% 先把数值返回的可能性扩到 6 列
if isnumeric(t)
    tt = t(:).';
else
    tt = [];
end
if ~isempty(tt)
    vec(1:min(6,numel(tt))) = tt(1:min(6,numel(tt)));
end

dx = x(m) - y(m);  % 误差向量
% 预计算一个 R 的兜底
Rtmp = NaN;
if nnz(m) >= 2
    C = corrcoef(x(m), y(m));
    if size(C,1) >= 2 && ~isnan(C(1,2)), Rtmp = C(1,2); end
end

% --- 列1: MBE ---
if isnan(vec(1))
    if isstruct(t)
        if isfield(t,'MBE'),  vec(1)=t.MBE;
        elseif isfield(t,'mbe'),  vec(1)=t.mbe;
        elseif isfield(t,'Bias'), vec(1)=t.Bias;
        elseif isfield(t,'bias'), vec(1)=t.bias;
        else, vec(1)=mean(dx,'omitnan');
        end
    else
        vec(1)=mean(dx,'omitnan');
    end
end

% --- 列2: MAE ---
if isnan(vec(2))
    if isstruct(t) && isfield(t,'MAE'), vec(2)=t.MAE;
    elseif isstruct(t) && isfield(t,'mae'), vec(2)=t.mae;
    else, vec(2)=mean(abs(dx),'omitnan');
    end
end

% --- 列3: RMSE ---
if isnan(vec(3))
    if isstruct(t) && isfield(t,'RMSE'), vec(3)=t.RMSE;
    elseif isstruct(t) && isfield(t,'rmse'), vec(3)=t.rmse;
    else, vec(3)=sqrt(mean(dx.^2,'omitnan'));
    end
end

% --- 列4: R ---
if isnan(vec(4))
    if isstruct(t)
        if     isfield(t,'R'),    vec(4)=t.R;
        elseif isfield(t,'r'),    vec(4)=t.r;
        elseif isfield(t,'Corr'), vec(4)=t.Corr;
        elseif isfield(t,'corr'), vec(4)=t.corr;
        elseif ~isnan(Rtmp),      vec(4)=Rtmp;
        end
    elseif ~isnan(Rtmp)
        vec(4)=Rtmp;
    end
end

% --- 列5: R2 ---
if isnan(vec(5))
    if isstruct(t)
        if     isfield(t,'R2'), vec(5)=t.R2;
        elseif isfield(t,'r2'), vec(5)=t.r2;
        elseif ~isnan(vec(4)),  vec(5)=vec(4).^2;
        elseif ~isnan(Rtmp),    vec(5)=Rtmp.^2;
        end
    else
        if ~isnan(vec(4)), vec(5)=vec(4).^2; elseif ~isnan(Rtmp), vec(5)=Rtmp.^2; end
    end
end

% --- 列6: COR（与 R 取同值，若无单独 COR 返回）---
if isnan(vec(6))
    if isstruct(t)
        if     isfield(t,'COR'),  vec(6)=t.COR;
        elseif isfield(t,'Corr'), vec(6)=t.Corr;
        elseif isfield(t,'r'),    vec(6)=t.r;
        elseif ~isnan(vec(4)),    vec(6)=vec(4);
        elseif ~isnan(Rtmp),      vec(6)=Rtmp;
        end
    else
        if ~isnan(vec(4)), vec(6)=vec(4); elseif ~isnan(Rtmp), vec(6)=Rtmp; end
    end
end
% === 六列保证都尽力填完 ===

    E_ws_cfd(idx,:) = vec;

    % 风向（WRF）
    x = dir_wrf_i; y = d_o; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); vec = nan(1,6);
    % === 统一填充 [MBE MAE RMSE R R2 COR] 六列（显式解析+兜底） ===
% 先把数值返回的可能性扩到 6 列
if isnumeric(t)
    tt = t(:).';
else
    tt = [];
end
if ~isempty(tt)
    vec(1:min(6,numel(tt))) = tt(1:min(6,numel(tt)));
end

dx = x(m) - y(m);  % 误差向量
% 预计算一个 R 的兜底
Rtmp = NaN;
if nnz(m) >= 2
    C = corrcoef(x(m), y(m));
    if size(C,1) >= 2 && ~isnan(C(1,2)), Rtmp = C(1,2); end
end

% --- 列1: MBE ---
if isnan(vec(1))
    if isstruct(t)
        if isfield(t,'MBE'),  vec(1)=t.MBE;
        elseif isfield(t,'mbe'),  vec(1)=t.mbe;
        elseif isfield(t,'Bias'), vec(1)=t.Bias;
        elseif isfield(t,'bias'), vec(1)=t.bias;
        else, vec(1)=mean(dx,'omitnan');
        end
    else
        vec(1)=mean(dx,'omitnan');
    end
end

% --- 列2: MAE ---
if isnan(vec(2))
    if isstruct(t) && isfield(t,'MAE'), vec(2)=t.MAE;
    elseif isstruct(t) && isfield(t,'mae'), vec(2)=t.mae;
    else, vec(2)=mean(abs(dx),'omitnan');
    end
end

% --- 列3: RMSE ---
if isnan(vec(3))
    if isstruct(t) && isfield(t,'RMSE'), vec(3)=t.RMSE;
    elseif isstruct(t) && isfield(t,'rmse'), vec(3)=t.rmse;
    else, vec(3)=sqrt(mean(dx.^2,'omitnan'));
    end
end

% --- 列4: R ---
if isnan(vec(4))
    if isstruct(t)
        if     isfield(t,'R'),    vec(4)=t.R;
        elseif isfield(t,'r'),    vec(4)=t.r;
        elseif isfield(t,'Corr'), vec(4)=t.Corr;
        elseif isfield(t,'corr'), vec(4)=t.corr;
        elseif ~isnan(Rtmp),      vec(4)=Rtmp;
        end
    elseif ~isnan(Rtmp)
        vec(4)=Rtmp;
    end
end

% --- 列5: R2 ---
if isnan(vec(5))
    if isstruct(t)
        if     isfield(t,'R2'), vec(5)=t.R2;
        elseif isfield(t,'r2'), vec(5)=t.r2;
        elseif ~isnan(vec(4)),  vec(5)=vec(4).^2;
        elseif ~isnan(Rtmp),    vec(5)=Rtmp.^2;
        end
    else
        if ~isnan(vec(4)), vec(5)=vec(4).^2; elseif ~isnan(Rtmp), vec(5)=Rtmp.^2; end
    end
end

% --- 列6: COR（与 R 取同值，若无单独 COR 返回）---
if isnan(vec(6))
    if isstruct(t)
        if     isfield(t,'COR'),  vec(6)=t.COR;
        elseif isfield(t,'Corr'), vec(6)=t.Corr;
        elseif isfield(t,'r'),    vec(6)=t.r;
        elseif ~isnan(vec(4)),    vec(6)=vec(4);
        elseif ~isnan(Rtmp),      vec(6)=Rtmp;
        end
    else
        if ~isnan(vec(4)), vec(6)=vec(4); elseif ~isnan(Rtmp), vec(6)=Rtmp; end
    end
end
% === 六列保证都尽力填完 ===

    E_wd_wrf(idx,:) = vec;

    % 风向（CFD）
    x = dir_cfd_i; y = d_o; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); vec = nan(1,6);
    % === 统一填充 [MBE MAE RMSE R R2 COR] 六列（显式解析+兜底） ===
% 先把数值返回的可能性扩到 6 列
if isnumeric(t)
    tt = t(:).';
else
    tt = [];
end
if ~isempty(tt)
    vec(1:min(6,numel(tt))) = tt(1:min(6,numel(tt)));
end

dx = x(m) - y(m);  % 误差向量
% 预计算一个 R 的兜底
Rtmp = NaN;
if nnz(m) >= 2
    C = corrcoef(x(m), y(m));
    if size(C,1) >= 2 && ~isnan(C(1,2)), Rtmp = C(1,2); end
end

% --- 列1: MBE ---
if isnan(vec(1))
    if isstruct(t)
        if isfield(t,'MBE'),  vec(1)=t.MBE;
        elseif isfield(t,'mbe'),  vec(1)=t.mbe;
        elseif isfield(t,'Bias'), vec(1)=t.Bias;
        elseif isfield(t,'bias'), vec(1)=t.bias;
        else, vec(1)=mean(dx,'omitnan');
        end
    else
        vec(1)=mean(dx,'omitnan');
    end
end

% --- 列2: MAE ---
if isnan(vec(2))
    if isstruct(t) && isfield(t,'MAE'), vec(2)=t.MAE;
    elseif isstruct(t) && isfield(t,'mae'), vec(2)=t.mae;
    else, vec(2)=mean(abs(dx),'omitnan');
    end
end

% --- 列3: RMSE ---
if isnan(vec(3))
    if isstruct(t) && isfield(t,'RMSE'), vec(3)=t.RMSE;
    elseif isstruct(t) && isfield(t,'rmse'), vec(3)=t.rmse;
    else, vec(3)=sqrt(mean(dx.^2,'omitnan'));
    end
end

% --- 列4: R ---
if isnan(vec(4))
    if isstruct(t)
        if     isfield(t,'R'),    vec(4)=t.R;
        elseif isfield(t,'r'),    vec(4)=t.r;
        elseif isfield(t,'Corr'), vec(4)=t.Corr;
        elseif isfield(t,'corr'), vec(4)=t.corr;
        elseif ~isnan(Rtmp),      vec(4)=Rtmp;
        end
    elseif ~isnan(Rtmp)
        vec(4)=Rtmp;
    end
end

% --- 列5: R2 ---
if isnan(vec(5))
    if isstruct(t)
        if     isfield(t,'R2'), vec(5)=t.R2;
        elseif isfield(t,'r2'), vec(5)=t.r2;
        elseif ~isnan(vec(4)),  vec(5)=vec(4).^2;
        elseif ~isnan(Rtmp),    vec(5)=Rtmp.^2;
        end
    else
        if ~isnan(vec(4)), vec(5)=vec(4).^2; elseif ~isnan(Rtmp), vec(5)=Rtmp.^2; end
    end
end

% --- 列6: COR（与 R 取同值，若无单独 COR 返回）---
if isnan(vec(6))
    if isstruct(t)
        if     isfield(t,'COR'),  vec(6)=t.COR;
        elseif isfield(t,'Corr'), vec(6)=t.Corr;
        elseif isfield(t,'r'),    vec(6)=t.r;
        elseif ~isnan(vec(4)),    vec(6)=vec(4);
        elseif ~isnan(Rtmp),      vec(6)=Rtmp;
        end
    else
        if ~isnan(vec(4)), vec(6)=vec(4); elseif ~isnan(Rtmp), vec(6)=Rtmp; end
    end
end
% === 六列保证都尽力填完 ===

    E_wd_cfd(idx,:) = vec;

    % TKE（WRF）
    x = tke_wrf_i; y = tke_o; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); vec = nan(1,6);
    % === 统一填充 [MBE MAE RMSE R R2 COR] 六列（显式解析+兜底） ===
% 先把数值返回的可能性扩到 6 列
if isnumeric(t)
    tt = t(:).';
else
    tt = [];
end
if ~isempty(tt)
    vec(1:min(6,numel(tt))) = tt(1:min(6,numel(tt)));
end

dx = x(m) - y(m);  % 误差向量
% 预计算一个 R 的兜底
Rtmp = NaN;
if nnz(m) >= 2
    C = corrcoef(x(m), y(m));
    if size(C,1) >= 2 && ~isnan(C(1,2)), Rtmp = C(1,2); end
end

% --- 列1: MBE ---
if isnan(vec(1))
    if isstruct(t)
        if isfield(t,'MBE'),  vec(1)=t.MBE;
        elseif isfield(t,'mbe'),  vec(1)=t.mbe;
        elseif isfield(t,'Bias'), vec(1)=t.Bias;
        elseif isfield(t,'bias'), vec(1)=t.bias;
        else, vec(1)=mean(dx,'omitnan');
        end
    else
        vec(1)=mean(dx,'omitnan');
    end
end

% --- 列2: MAE ---
if isnan(vec(2))
    if isstruct(t) && isfield(t,'MAE'), vec(2)=t.MAE;
    elseif isstruct(t) && isfield(t,'mae'), vec(2)=t.mae;
    else, vec(2)=mean(abs(dx),'omitnan');
    end
end

% --- 列3: RMSE ---
if isnan(vec(3))
    if isstruct(t) && isfield(t,'RMSE'), vec(3)=t.RMSE;
    elseif isstruct(t) && isfield(t,'rmse'), vec(3)=t.rmse;
    else, vec(3)=sqrt(mean(dx.^2,'omitnan'));
    end
end

% --- 列4: R ---
if isnan(vec(4))
    if isstruct(t)
        if     isfield(t,'R'),    vec(4)=t.R;
        elseif isfield(t,'r'),    vec(4)=t.r;
        elseif isfield(t,'Corr'), vec(4)=t.Corr;
        elseif isfield(t,'corr'), vec(4)=t.corr;
        elseif ~isnan(Rtmp),      vec(4)=Rtmp;
        end
    elseif ~isnan(Rtmp)
        vec(4)=Rtmp;
    end
end

% --- 列5: R2 ---
if isnan(vec(5))
    if isstruct(t)
        if     isfield(t,'R2'), vec(5)=t.R2;
        elseif isfield(t,'r2'), vec(5)=t.r2;
        elseif ~isnan(vec(4)),  vec(5)=vec(4).^2;
        elseif ~isnan(Rtmp),    vec(5)=Rtmp.^2;
        end
    else
        if ~isnan(vec(4)), vec(5)=vec(4).^2; elseif ~isnan(Rtmp), vec(5)=Rtmp.^2; end
    end
end

% --- 列6: COR（与 R 取同值，若无单独 COR 返回）---
if isnan(vec(6))
    if isstruct(t)
        if     isfield(t,'COR'),  vec(6)=t.COR;
        elseif isfield(t,'Corr'), vec(6)=t.Corr;
        elseif isfield(t,'r'),    vec(6)=t.r;
        elseif ~isnan(vec(4)),    vec(6)=vec(4);
        elseif ~isnan(Rtmp),      vec(6)=Rtmp;
        end
    else
        if ~isnan(vec(4)), vec(6)=vec(4); elseif ~isnan(Rtmp), vec(6)=Rtmp; end
    end
end
% === 六列保证都尽力填完 ===

    E_tke_wrf(idx,:) = vec;

    % TKE（CFD）
    x = tke_cfd_i; y = tke_o; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); vec = nan(1,6);
    % === 统一填充 [MBE MAE RMSE R R2 COR] 六列（显式解析+兜底） ===
% 先把数值返回的可能性扩到 6 列
if isnumeric(t)
    tt = t(:).';
else
    tt = [];
end
if ~isempty(tt)
    vec(1:min(6,numel(tt))) = tt(1:min(6,numel(tt)));
end

dx = x(m) - y(m);  % 误差向量
% 预计算一个 R 的兜底
Rtmp = NaN;
if nnz(m) >= 2
    C = corrcoef(x(m), y(m));
    if size(C,1) >= 2 && ~isnan(C(1,2)), Rtmp = C(1,2); end
end

% --- 列1: MBE ---
if isnan(vec(1))
    if isstruct(t)
        if isfield(t,'MBE'),  vec(1)=t.MBE;
        elseif isfield(t,'mbe'),  vec(1)=t.mbe;
        elseif isfield(t,'Bias'), vec(1)=t.Bias;
        elseif isfield(t,'bias'), vec(1)=t.bias;
        else, vec(1)=mean(dx,'omitnan');
        end
    else
        vec(1)=mean(dx,'omitnan');
    end
end

% --- 列2: MAE ---
if isnan(vec(2))
    if isstruct(t) && isfield(t,'MAE'), vec(2)=t.MAE;
    elseif isstruct(t) && isfield(t,'mae'), vec(2)=t.mae;
    else, vec(2)=mean(abs(dx),'omitnan');
    end
end

% --- 列3: RMSE ---
if isnan(vec(3))
    if isstruct(t) && isfield(t,'RMSE'), vec(3)=t.RMSE;
    elseif isstruct(t) && isfield(t,'rmse'), vec(3)=t.rmse;
    else, vec(3)=sqrt(mean(dx.^2,'omitnan'));
    end
end

% --- 列4: R ---
if isnan(vec(4))
    if isstruct(t)
        if     isfield(t,'R'),    vec(4)=t.R;
        elseif isfield(t,'r'),    vec(4)=t.r;
        elseif isfield(t,'Corr'), vec(4)=t.Corr;
        elseif isfield(t,'corr'), vec(4)=t.corr;
        elseif ~isnan(Rtmp),      vec(4)=Rtmp;
        end
    elseif ~isnan(Rtmp)
        vec(4)=Rtmp;
    end
end

% --- 列5: R2 ---
if isnan(vec(5))
    if isstruct(t)
        if     isfield(t,'R2'), vec(5)=t.R2;
        elseif isfield(t,'r2'), vec(5)=t.r2;
        elseif ~isnan(vec(4)),  vec(5)=vec(4).^2;
        elseif ~isnan(Rtmp),    vec(5)=Rtmp.^2;
        end
    else
        if ~isnan(vec(4)), vec(5)=vec(4).^2; elseif ~isnan(Rtmp), vec(5)=Rtmp.^2; end
    end
end

% --- 列6: COR（与 R 取同值，若无单独 COR 返回）---
if isnan(vec(6))
    if isstruct(t)
        if     isfield(t,'COR'),  vec(6)=t.COR;
        elseif isfield(t,'Corr'), vec(6)=t.Corr;
        elseif isfield(t,'r'),    vec(6)=t.r;
        elseif ~isnan(vec(4)),    vec(6)=vec(4);
        elseif ~isnan(Rtmp),      vec(6)=Rtmp;
        end
    else
        if ~isnan(vec(4)), vec(6)=vec(4); elseif ~isnan(Rtmp), vec(6)=Rtmp; end
    end
end
% === 六列保证都尽力填完 ===

    E_tke_cfd(idx,:) = vec;

    % TI（WRF）
    x = ti_wrf_i; y = ti_o; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); vec = nan(1,6);
    % === 统一填充 [MBE MAE RMSE R R2 COR] 六列（显式解析+兜底） ===
% 先把数值返回的可能性扩到 6 列
if isnumeric(t)
    tt = t(:).';
else
    tt = [];
end
if ~isempty(tt)
    vec(1:min(6,numel(tt))) = tt(1:min(6,numel(tt)));
end

dx = x(m) - y(m);  % 误差向量
% 预计算一个 R 的兜底
Rtmp = NaN;
if nnz(m) >= 2
    C = corrcoef(x(m), y(m));
    if size(C,1) >= 2 && ~isnan(C(1,2)), Rtmp = C(1,2); end
end

% --- 列1: MBE ---
if isnan(vec(1))
    if isstruct(t)
        if isfield(t,'MBE'),  vec(1)=t.MBE;
        elseif isfield(t,'mbe'),  vec(1)=t.mbe;
        elseif isfield(t,'Bias'), vec(1)=t.Bias;
        elseif isfield(t,'bias'), vec(1)=t.bias;
        else, vec(1)=mean(dx,'omitnan');
        end
    else
        vec(1)=mean(dx,'omitnan');
    end
end

% --- 列2: MAE ---
if isnan(vec(2))
    if isstruct(t) && isfield(t,'MAE'), vec(2)=t.MAE;
    elseif isstruct(t) && isfield(t,'mae'), vec(2)=t.mae;
    else, vec(2)=mean(abs(dx),'omitnan');
    end
end

% --- 列3: RMSE ---
if isnan(vec(3))
    if isstruct(t) && isfield(t,'RMSE'), vec(3)=t.RMSE;
    elseif isstruct(t) && isfield(t,'rmse'), vec(3)=t.rmse;
    else, vec(3)=sqrt(mean(dx.^2,'omitnan'));
    end
end

% --- 列4: R ---
if isnan(vec(4))
    if isstruct(t)
        if     isfield(t,'R'),    vec(4)=t.R;
        elseif isfield(t,'r'),    vec(4)=t.r;
        elseif isfield(t,'Corr'), vec(4)=t.Corr;
        elseif isfield(t,'corr'), vec(4)=t.corr;
        elseif ~isnan(Rtmp),      vec(4)=Rtmp;
        end
    elseif ~isnan(Rtmp)
        vec(4)=Rtmp;
    end
end

% --- 列5: R2 ---
if isnan(vec(5))
    if isstruct(t)
        if     isfield(t,'R2'), vec(5)=t.R2;
        elseif isfield(t,'r2'), vec(5)=t.r2;
        elseif ~isnan(vec(4)),  vec(5)=vec(4).^2;
        elseif ~isnan(Rtmp),    vec(5)=Rtmp.^2;
        end
    else
        if ~isnan(vec(4)), vec(5)=vec(4).^2; elseif ~isnan(Rtmp), vec(5)=Rtmp.^2; end
    end
end

% --- 列6: COR（与 R 取同值，若无单独 COR 返回）---
if isnan(vec(6))
    if isstruct(t)
        if     isfield(t,'COR'),  vec(6)=t.COR;
        elseif isfield(t,'Corr'), vec(6)=t.Corr;
        elseif isfield(t,'r'),    vec(6)=t.r;
        elseif ~isnan(vec(4)),    vec(6)=vec(4);
        elseif ~isnan(Rtmp),      vec(6)=Rtmp;
        end
    else
        if ~isnan(vec(4)), vec(6)=vec(4); elseif ~isnan(Rtmp), vec(6)=Rtmp; end
    end
end
% === 六列保证都尽力填完 ===

    E_ti_wrf(idx,:) = vec;

    % TI（CFD）
    x = ti_cfd_i; y = ti_o; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); vec = nan(1,6);
    % === 统一填充 [MBE MAE RMSE R R2 COR] 六列（显式解析+兜底） ===
% 先把数值返回的可能性扩到 6 列
if isnumeric(t)
    tt = t(:).';
else
    tt = [];
end
if ~isempty(tt)
    vec(1:min(6,numel(tt))) = tt(1:min(6,numel(tt)));
end

dx = x(m) - y(m);  % 误差向量
% 预计算一个 R 的兜底
Rtmp = NaN;
if nnz(m) >= 2
    C = corrcoef(x(m), y(m));
    if size(C,1) >= 2 && ~isnan(C(1,2)), Rtmp = C(1,2); end
end

% --- 列1: MBE ---
if isnan(vec(1))
    if isstruct(t)
        if isfield(t,'MBE'),  vec(1)=t.MBE;
        elseif isfield(t,'mbe'),  vec(1)=t.mbe;
        elseif isfield(t,'Bias'), vec(1)=t.Bias;
        elseif isfield(t,'bias'), vec(1)=t.bias;
        else, vec(1)=mean(dx,'omitnan');
        end
    else
        vec(1)=mean(dx,'omitnan');
    end
end

% --- 列2: MAE ---
if isnan(vec(2))
    if isstruct(t) && isfield(t,'MAE'), vec(2)=t.MAE;
    elseif isstruct(t) && isfield(t,'mae'), vec(2)=t.mae;
    else, vec(2)=mean(abs(dx),'omitnan');
    end
end

% --- 列3: RMSE ---
if isnan(vec(3))
    if isstruct(t) && isfield(t,'RMSE'), vec(3)=t.RMSE;
    elseif isstruct(t) && isfield(t,'rmse'), vec(3)=t.rmse;
    else, vec(3)=sqrt(mean(dx.^2,'omitnan'));
    end
end

% --- 列4: R ---
if isnan(vec(4))
    if isstruct(t)
        if     isfield(t,'R'),    vec(4)=t.R;
        elseif isfield(t,'r'),    vec(4)=t.r;
        elseif isfield(t,'Corr'), vec(4)=t.Corr;
        elseif isfield(t,'corr'), vec(4)=t.corr;
        elseif ~isnan(Rtmp),      vec(4)=Rtmp;
        end
    elseif ~isnan(Rtmp)
        vec(4)=Rtmp;
    end
end

% --- 列5: R2 ---
if isnan(vec(5))
    if isstruct(t)
        if     isfield(t,'R2'), vec(5)=t.R2;
        elseif isfield(t,'r2'), vec(5)=t.r2;
        elseif ~isnan(vec(4)),  vec(5)=vec(4).^2;
        elseif ~isnan(Rtmp),    vec(5)=Rtmp.^2;
        end
    else
        if ~isnan(vec(4)), vec(5)=vec(4).^2; elseif ~isnan(Rtmp), vec(5)=Rtmp.^2; end
    end
end

% --- 列6: COR（与 R 取同值，若无单独 COR 返回）---
if isnan(vec(6))
    if isstruct(t)
        if     isfield(t,'COR'),  vec(6)=t.COR;
        elseif isfield(t,'Corr'), vec(6)=t.Corr;
        elseif isfield(t,'r'),    vec(6)=t.r;
        elseif ~isnan(vec(4)),    vec(6)=vec(4);
        elseif ~isnan(Rtmp),      vec(6)=Rtmp;
        end
    else
        if ~isnan(vec(4)), vec(6)=vec(4); elseif ~isnan(Rtmp), vec(6)=Rtmp; end
    end
end
% === 六列保证都尽力填完 ===

    E_ti_cfd(idx,:) = vec;



    % ---------- 绘图（该 10min 的 4 张图） ----------
    tlab = labels_fig{idx};

    % 风速
    figure(100+idx); clf; hold on; grid on; box on;
    plot(um_wrf_i,  z_obs, '-o', 'Color', c1, 'LineWidth', 1.5, 'MarkerSize',4);
    plot(um_cfd_i,  z_obs, '-s', 'Color', c2, 'LineWidth', 1.5, 'MarkerSize',4);
    plot(uo,        z_obs, mk,  'MarkerFaceColor','k','MarkerSize',5);
    xlabel('Wind speed (m/s)'); ylabel('Height (m)');
    title(['Wind speed profile — ' tlab]); legend('WRF','CFD','Obs','Location','best'); set(gca,'YDir','normal');

    % 风向（已偏移）
    figure(200+idx); clf; hold on; grid on; box on;
    plot(dir_wrf_i, z_obs, '-o', 'Color', c1, 'LineWidth', 1.5, 'MarkerSize',4);
    plot(dir_cfd_i, z_obs, '-s', 'Color', c2, 'LineWidth', 1.5, 'MarkerSize',4);
    plot(d_o,       z_obs, mk,  'MarkerFaceColor','k','MarkerSize',5);
    xlabel('Wind direction (deg, shifted)'); ylabel('Height (m)');
    xlim([0 360]); title(['Wind direction (shifted) — ' tlab]);
    legend('WRF','CFD','Obs','Location','best'); set(gca,'YDir','normal');

    % TKE
    figure(300+idx); clf; hold on; grid on; box on;
    plot(tke_wrf_i, z_obs, '-o', 'Color', c1, 'LineWidth', 1.5, 'MarkerSize',4);
    plot(tke_cfd_i, z_obs, '-s', 'Color', c2, 'LineWidth', 1.5, 'MarkerSize',4);
    plot(tke_o,     z_obs, mk,  'MarkerFaceColor','k','MarkerSize',5);
    xlabel('TKE (m^2/s^2)'); ylabel('Height (m)');
    title(['TKE profile — ' tlab]); legend('WRF','CFD','Obs','Location','best'); set(gca,'YDir','normal');

    % TI
    figure(400+idx); clf; hold on; grid on; box on;
    plot(ti_wrf_i,  z_obs, '-o', 'Color', c1, 'LineWidth', 1.5, 'MarkerSize',4);
    plot(ti_cfd_i,  z_obs, '-s', 'Color', c2, 'LineWidth', 1.5, 'MarkerSize',4);
    plot(ti_o,      z_obs, mk,  'MarkerFaceColor','k','MarkerSize',5);
    xlabel('TI (-)'); ylabel('Height (m)');
    title(['TI profile — ' tlab]); legend('WRF','CFD','Obs','Location','best'); set(gca,'YDir','normal');
end

%% ------------------- 平均（15:20–16:00） -------------------
% 平均 U（WRF）
M = Umag_wrf_10(bins_avg,:); m=~isnan(M); c=sum(m,1); M(~m)=0;
um_wrf_avg = (sum(M,1)./max(c,1)).'; um_wrf_avg(c==0)=NaN;

% 平均风向（WRF，已偏移）
M = DIR_wrf_10s(bins_avg,:); m=~isnan(M); c=sum(m,1); M(~m)=0;
dir_wrf_avg = (sum(M,1)./max(c,1)).'; dir_wrf_avg(c==0)=NaN;

% 平均 TKE（WRF）
M = TKE_wrf_10(bins_avg,:); m=~isnan(M); c=sum(m,1); M(~m)=0;
tke_wrf_avg = (sum(M,1)./max(c,1)).'; tke_wrf_avg(c==0)=NaN;

% 由平均 TKE 与平均 U 推平均 TI
ti_wrf_avg = sqrt(2*tke_wrf_avg/3) ./ max(um_wrf_avg, eps);

% 插值到观测高度
um_wrf_avg_i  = interp1(H_wrf(:), um_wrf_avg,  z_obs, 'linear', 'extrap');
dir_wrf_avg_i = interp1(H_wrf(:), dir_wrf_avg, z_obs, 'linear', 'extrap');
tke_wrf_avg_i = interp1(H_wrf(:), tke_wrf_avg, z_obs, 'linear', 'extrap');
ti_wrf_avg_i  = interp1(H_wrf(:), ti_wrf_avg,  z_obs, 'linear', 'extrap');

% CFD 平均插值
um_cfd_avg_i  = interp1(H_cfd, CFD_avg.Umag, z_obs, 'linear', 'extrap');
dir_cfd_avg_i = interp1(H_cfd, CFD_avg.DIRs, z_obs, 'linear', 'extrap');
tke_cfd_avg_i = interp1(H_cfd, CFD_avg.TKE,  z_obs, 'linear', 'extrap');
ti_cfd_avg_i  = interp1(H_cfd, CFD_avg.TI,   z_obs, 'linear', 'extrap');

% Obs 平均（忽略 NaN）
M = U_obs(bins_avg,:); m=~isnan(M); c=sum(m,1); M(~m)=0;
Uo_avg = (sum(M,1)./max(c,1)).'; Uo_avg(c==0)=NaN;

M = DIR_obs_s(bins_avg,:); m=~isnan(M); c=sum(m,1); M(~m)=0;
Do_avg = (sum(M,1)./max(c,1)).'; Do_avg(c==0)=NaN;

M = Ustd_obs(bins_avg,:); m=~isnan(M); c=sum(m,1); M(~m)=0;
Ustd_avg = (sum(M,1)./max(c,1)).'; Ustd_avg(c==0)=NaN;

M = Vstd_obs(bins_avg,:); m=~isnan(M); c=sum(m,1); M(~m)=0;
Vstd_avg = (sum(M,1)./max(c,1)).'; Vstd_avg(c==0)=NaN;

TKEo_avg = 0.5*(Ustd_avg.^2 + Vstd_avg.^2);
TIo_avg  = sqrt( (Ustd_avg.^2 + Vstd_avg.^2) ./ max(Uo_avg.^2,eps) / 3 );

% ================= 平均误差（6列：MBE MAE RMSE R R2 COR；显式解析+兜底） =================
% 风速（WRF 平均）
x = um_wrf_avg_i; y = Uo_avg; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); E_ws_wrf_avg = nan(1,6);
if isnumeric(t), tt=t(:).'; else, tt=[]; end
if ~isempty(tt), E_ws_wrf_avg(1:min(6,numel(tt)))=tt(1:min(6,numel(tt))); end
dx = x(m) - y(m); Rtmp = NaN; if nnz(m)>=2, C=corrcoef(x(m),y(m)); if size(C,1)>=2 && ~isnan(C(1,2)), Rtmp=C(1,2); end; end
if isnan(E_ws_wrf_avg(1)), if isstruct(t)
        if isfield(t,'MBE'),E_ws_wrf_avg(1)=t.MBE; elseif isfield(t,'mbe'),E_ws_wrf_avg(1)=t.mbe; elseif isfield(t,'Bias'),E_ws_wrf_avg(1)=t.Bias; elseif isfield(t,'bias'),E_ws_wrf_avg(1)=t.bias; else, E_ws_wrf_avg(1)=mean(dx,'omitnan'); end
    else, E_ws_wrf_avg(1)=mean(dx,'omitnan'); end, end
if isnan(E_ws_wrf_avg(2)), if isstruct(t)&&isfield(t,'MAE'),E_ws_wrf_avg(2)=t.MAE; elseif isstruct(t)&&isfield(t,'mae'),E_ws_wrf_avg(2)=t.mae; else, E_ws_wrf_avg(2)=mean(abs(dx),'omitnan'); end, end
if isnan(E_ws_wrf_avg(3)), if isstruct(t)&&isfield(t,'RMSE'),E_ws_wrf_avg(3)=t.RMSE; elseif isstruct(t)&&isfield(t,'rmse'),E_ws_wrf_avg(3)=t.rmse; else, E_ws_wrf_avg(3)=sqrt(mean(dx.^2,'omitnan')); end, end
if isnan(E_ws_wrf_avg(4)), if isstruct(t)
        if isfield(t,'R'),E_ws_wrf_avg(4)=t.R; elseif isfield(t,'r'),E_ws_wrf_avg(4)=t.r; elseif isfield(t,'Corr'),E_ws_wrf_avg(4)=t.Corr; elseif isfield(t,'corr'),E_ws_wrf_avg(4)=t.corr; elseif ~isnan(Rtmp),E_ws_wrf_avg(4)=Rtmp; end
    elseif ~isnan(Rtmp), E_ws_wrf_avg(4)=Rtmp; end, end
if isnan(E_ws_wrf_avg(5)), if isstruct(t)
        if isfield(t,'R2'),E_ws_wrf_avg(5)=t.R2; elseif isfield(t,'r2'),E_ws_wrf_avg(5)=t.r2; elseif ~isnan(E_ws_wrf_avg(4)),E_ws_wrf_avg(5)=E_ws_wrf_avg(4).^2; elseif ~isnan(Rtmp),E_ws_wrf_avg(5)=Rtmp.^2; end
    else, if ~isnan(E_ws_wrf_avg(4)),E_ws_wrf_avg(5)=E_ws_wrf_avg(4).^2; elseif ~isnan(Rtmp),E_ws_wrf_avg(5)=Rtmp.^2; end, end, end
if isnan(E_ws_wrf_avg(6)), if isstruct(t)
        if isfield(t,'COR'),E_ws_wrf_avg(6)=t.COR; elseif isfield(t,'Corr'),E_ws_wrf_avg(6)=t.Corr; elseif isfield(t,'r'),E_ws_wrf_avg(6)=t.r; elseif ~isnan(E_ws_wrf_avg(4)),E_ws_wrf_avg(6)=E_ws_wrf_avg(4); elseif ~isnan(Rtmp),E_ws_wrf_avg(6)=Rtmp; end
    else, if ~isnan(E_ws_wrf_avg(4)),E_ws_wrf_avg(6)=E_ws_wrf_avg(4); elseif ~isnan(Rtmp),E_ws_wrf_avg(6)=Rtmp; end, end, end

% 风速（CFD 平均）
x = um_cfd_avg_i; y = Uo_avg; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); E_ws_cfd_avg = nan(1,6);
if isnumeric(t), tt=t(:).'; else, tt=[]; end
if ~isempty(tt), E_ws_cfd_avg(1:min(6,numel(tt)))=tt(1:min(6,numel(tt))); end
dx = x(m) - y(m); Rtmp = NaN; if nnz(m)>=2, C=corrcoef(x(m),y(m)); if size(C,1)>=2 && ~isnan(C(1,2)), Rtmp=C(1,2); end; end
if isnan(E_ws_cfd_avg(1)), if isstruct(t)
        if isfield(t,'MBE'),E_ws_cfd_avg(1)=t.MBE; elseif isfield(t,'mbe'),E_ws_cfd_avg(1)=t.mbe; elseif isfield(t,'Bias'),E_ws_cfd_avg(1)=t.Bias; elseif isfield(t,'bias'),E_ws_cfd_avg(1)=t.bias; else, E_ws_cfd_avg(1)=mean(dx,'omitnan'); end
    else, E_ws_cfd_avg(1)=mean(dx,'omitnan'); end, end
if isnan(E_ws_cfd_avg(2)), if isstruct(t)&&isfield(t,'MAE'),E_ws_cfd_avg(2)=t.MAE; elseif isstruct(t)&&isfield(t,'mae'),E_ws_cfd_avg(2)=t.mae; else, E_ws_cfd_avg(2)=mean(abs(dx),'omitnan'); end, end
if isnan(E_ws_cfd_avg(3)), if isstruct(t)&&isfield(t,'RMSE'),E_ws_cfd_avg(3)=t.RMSE; elseif isstruct(t)&&isfield(t,'rmse'),E_ws_cfd_avg(3)=t.rmse; else, E_ws_cfd_avg(3)=sqrt(mean(dx.^2,'omitnan')); end, end
if isnan(E_ws_cfd_avg(4)), if isstruct(t)
        if isfield(t,'R'),E_ws_cfd_avg(4)=t.R; elseif isfield(t,'r'),E_ws_cfd_avg(4)=t.r; elseif isfield(t,'Corr'),E_ws_cfd_avg(4)=t.Corr; elseif isfield(t,'corr'),E_ws_cfd_avg(4)=t.corr; elseif ~isnan(Rtmp),E_ws_cfd_avg(4)=Rtmp; end
    elseif ~isnan(Rtmp), E_ws_cfd_avg(4)=Rtmp; end, end
if isnan(E_ws_cfd_avg(5)), if isstruct(t)
        if isfield(t,'R2'),E_ws_cfd_avg(5)=t.R2; elseif isfield(t,'r2'),E_ws_cfd_avg(5)=t.r2; elseif ~isnan(E_ws_cfd_avg(4)),E_ws_cfd_avg(5)=E_ws_cfd_avg(4).^2; elseif ~isnan(Rtmp),E_ws_cfd_avg(5)=Rtmp.^2; end
    else, if ~isnan(E_ws_cfd_avg(4)),E_ws_cfd_avg(5)=E_ws_cfd_avg(4).^2; elseif ~isnan(Rtmp),E_ws_cfd_avg(5)=Rtmp.^2; end, end, end
if isnan(E_ws_cfd_avg(6)), if isstruct(t)
        if isfield(t,'COR'),E_ws_cfd_avg(6)=t.COR; elseif isfield(t,'Corr'),E_ws_cfd_avg(6)=t.Corr; elseif isfield(t,'r'),E_ws_cfd_avg(6)=t.r; elseif ~isnan(E_ws_cfd_avg(4)),E_ws_cfd_avg(6)=E_ws_cfd_avg(4); elseif ~isnan(Rtmp),E_ws_cfd_avg(6)=Rtmp; end
    else, if ~isnan(E_ws_cfd_avg(4)),E_ws_cfd_avg(6)=E_ws_cfd_avg(4); elseif ~isnan(Rtmp),E_ws_cfd_avg(6)=Rtmp; end, end, end

% 风向（WRF 平均）
x = dir_wrf_avg_i; y = Do_avg; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); E_wd_wrf_avg = nan(1,6);
if isnumeric(t), tt=t(:).'; else, tt=[]; end
if ~isempty(tt), E_wd_wrf_avg(1:min(6,numel(tt)))=tt(1:min(6,numel(tt))); end
dx = x(m) - y(m); Rtmp = NaN; if nnz(m)>=2, C=corrcoef(x(m),y(m)); if size(C,1)>=2 && ~isnan(C(1,2)), Rtmp=C(1,2); end; end
if isnan(E_wd_wrf_avg(1)), if isstruct(t)
        if isfield(t,'MBE'),E_wd_wrf_avg(1)=t.MBE; elseif isfield(t,'mbe'),E_wd_wrf_avg(1)=t.mbe; elseif isfield(t,'Bias'),E_wd_wrf_avg(1)=t.Bias; elseif isfield(t,'bias'),E_wd_wrf_avg(1)=t.bias; else, E_wd_wrf_avg(1)=mean(dx,'omitnan'); end
    else, E_wd_wrf_avg(1)=mean(dx,'omitnan'); end, end
if isnan(E_wd_wrf_avg(2)), if isstruct(t)&&isfield(t,'MAE'),E_wd_wrf_avg(2)=t.MAE; elseif isstruct(t)&&isfield(t,'mae'),E_wd_wrf_avg(2)=t.mae; else, E_wd_wrf_avg(2)=mean(abs(dx),'omitnan'); end, end
if isnan(E_wd_wrf_avg(3)), if isstruct(t)&&isfield(t,'RMSE'),E_wd_wrf_avg(3)=t.RMSE; elseif isstruct(t)&&isfield(t,'rmse'),E_wd_wrf_avg(3)=t.rmse; else, E_wd_wrf_avg(3)=sqrt(mean(dx.^2,'omitnan')); end, end
if isnan(E_wd_wrf_avg(4)), if isstruct(t)
        if isfield(t,'R'),E_wd_wrf_avg(4)=t.R; elseif isfield(t,'r'),E_wd_wrf_avg(4)=t.r; elseif isfield(t,'Corr'),E_wd_wrf_avg(4)=t.Corr; elseif isfield(t,'corr'),E_wd_wrf_avg(4)=t.corr; elseif ~isnan(Rtmp),E_wd_wrf_avg(4)=Rtmp; end
    elseif ~isnan(Rtmp), E_wd_wrf_avg(4)=Rtmp; end, end
if isnan(E_wd_wrf_avg(5)), if isstruct(t)
        if isfield(t,'R2'),E_wd_wrf_avg(5)=t.R2; elseif isfield(t,'r2'),E_wd_wrf_avg(5)=t.r2; elseif ~isnan(E_wd_wrf_avg(4)),E_wd_wrf_avg(5)=E_wd_wrf_avg(4).^2; elseif ~isnan(Rtmp),E_wd_wrf_avg(5)=Rtmp.^2; end
    else, if ~isnan(E_wd_wrf_avg(4)),E_wd_wrf_avg(5)=E_wd_wrf_avg(4).^2; elseif ~isnan(Rtmp),E_wd_wrf_avg(5)=Rtmp.^2; end, end, end
if isnan(E_wd_wrf_avg(6)), if isstruct(t)
        if isfield(t,'COR'),E_wd_wrf_avg(6)=t.COR; elseif isfield(t,'Corr'),E_wd_wrf_avg(6)=t.Corr; elseif isfield(t,'r'),E_wd_wrf_avg(6)=t.r; elseif ~isnan(E_wd_wrf_avg(4)),E_wd_wrf_avg(6)=E_wd_wrf_avg(4); elseif ~isnan(Rtmp),E_wd_wrf_avg(6)=Rtmp; end
    else, if ~isnan(E_wd_wrf_avg(4)),E_wd_wrf_avg(6)=E_wd_wrf_avg(4); elseif ~isnan(Rtmp),E_wd_wrf_avg(6)=Rtmp; end, end, end

% 风向（CFD 平均）
x = dir_cfd_avg_i; y = Do_avg; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); E_wd_cfd_avg = nan(1,6);
if isnumeric(t), tt=t(:).'; else, tt=[]; end
if ~isempty(tt), E_wd_cfd_avg(1:min(6,numel(tt)))=tt(1:min(6,numel(tt))); end
dx = x(m) - y(m); Rtmp = NaN; if nnz(m)>=2, C=corrcoef(x(m),y(m)); if size(C,1)>=2 && ~isnan(C(1,2)), Rtmp=C(1,2); end; end
if isnan(E_wd_cfd_avg(1)), if isstruct(t)
        if isfield(t,'MBE'),E_wd_cfd_avg(1)=t.MBE; elseif isfield(t,'mbe'),E_wd_cfd_avg(1)=t.mbe; elseif isfield(t,'Bias'),E_wd_cfd_avg(1)=t.Bias; elseif isfield(t,'bias'),E_wd_cfd_avg(1)=t.bias; else, E_wd_cfd_avg(1)=mean(dx,'omitnan'); end
    else, E_wd_cfd_avg(1)=mean(dx,'omitnan'); end, end
if isnan(E_wd_cfd_avg(2)), if isstruct(t)&&isfield(t,'MAE'),E_wd_cfd_avg(2)=t.MAE; elseif isstruct(t)&&isfield(t,'mae'),E_wd_cfd_avg(2)=t.mae; else, E_wd_cfd_avg(2)=mean(abs(dx),'omitnan'); end, end
if isnan(E_wd_cfd_avg(3)), if isstruct(t)&&isfield(t,'RMSE'),E_wd_cfd_avg(3)=t.RMSE; elseif isstruct(t)&&isfield(t,'rmse'),E_wd_cfd_avg(3)=t.rmse; else, E_wd_cfd_avg(3)=sqrt(mean(dx.^2,'omitnan')); end, end
if isnan(E_wd_cfd_avg(4)), if isstruct(t)
        if isfield(t,'R'),E_wd_cfd_avg(4)=t.R; elseif isfield(t,'r'),E_wd_cfd_avg(4)=t.r; elseif isfield(t,'Corr'),E_wd_cfd_avg(4)=t.Corr; elseif isfield(t,'corr'),E_wd_cfd_avg(4)=t.corr; elseif ~isnan(Rtmp),E_wd_cfd_avg(4)=Rtmp; end
    elseif ~isnan(Rtmp), E_wd_cfd_avg(4)=Rtmp; end, end
if isnan(E_wd_cfd_avg(5)), if isstruct(t)
        if isfield(t,'R2'),E_wd_cfd_avg(5)=t.R2; elseif isfield(t,'r2'),E_wd_cfd_avg(5)=t.r2; elseif ~isnan(E_wd_cfd_avg(4)),E_wd_cfd_avg(5)=E_wd_cfd_avg(4).^2; elseif ~isnan(Rtmp),E_wd_cfd_avg(5)=Rtmp.^2; end
    else, if ~isnan(E_wd_cfd_avg(4)),E_wd_cfd_avg(5)=E_wd_cfd_avg(4).^2; elseif ~isnan(Rtmp),E_wd_cfd_avg(5)=Rtmp.^2; end, end, end
if isnan(E_wd_cfd_avg(6)), if isstruct(t)
        if isfield(t,'COR'),E_wd_cfd_avg(6)=t.COR; elseif isfield(t,'Corr'),E_wd_cfd_avg(6)=t.Corr; elseif isfield(t,'r'),E_wd_cfd_avg(6)=t.r; elseif ~isnan(E_wd_cfd_avg(4)),E_wd_cfd_avg(6)=E_wd_cfd_avg(4); elseif ~isnan(Rtmp),E_wd_cfd_avg(6)=Rtmp; end
    else, if ~isnan(E_wd_cfd_avg(4)),E_wd_cfd_avg(6)=E_wd_cfd_avg(4); elseif ~isnan(Rtmp),E_wd_cfd_avg(6)=Rtmp; end, end, end

% TKE（WRF 平均）
x = tke_wrf_avg_i; y = TKEo_avg; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); E_tke_wrf_avg = nan(1,6);
if isnumeric(t), tt=t(:).'; else, tt=[]; end
if ~isempty(tt), E_tke_wrf_avg(1:min(6,numel(tt)))=tt(1:min(6,numel(tt))); end
dx = x(m) - y(m); Rtmp = NaN; if nnz(m)>=2, C=corrcoef(x(m),y(m)); if size(C,1)>=2 && ~isnan(C(1,2)), Rtmp=C(1,2); end; end
if isnan(E_tke_wrf_avg(1)), if isstruct(t)
        if isfield(t,'MBE'),E_tke_wrf_avg(1)=t.MBE; elseif isfield(t,'mbe'),E_tke_wrf_avg(1)=t.mbe; elseif isfield(t,'Bias'),E_tke_wrf_avg(1)=t.Bias; elseif isfield(t,'bias'),E_tke_wrf_avg(1)=t.bias; else, E_tke_wrf_avg(1)=mean(dx,'omitnan'); end
    else, E_tke_wrf_avg(1)=mean(dx,'omitnan'); end, end
if isnan(E_tke_wrf_avg(2)), if isstruct(t)&&isfield(t,'MAE'),E_tke_wrf_avg(2)=t.MAE; elseif isstruct(t)&&isfield(t,'mae'),E_tke_wrf_avg(2)=t.mae; else, E_tke_wrf_avg(2)=mean(abs(dx),'omitnan'); end, end
if isnan(E_tke_wrf_avg(3)), if isstruct(t)&&isfield(t,'RMSE'),E_tke_wrf_avg(3)=t.RMSE; elseif isstruct(t)&&isfield(t,'rmse'),E_tke_wrf_avg(3)=t.rmse; else, E_tke_wrf_avg(3)=sqrt(mean(dx.^2,'omitnan')); end, end
if isnan(E_tke_wrf_avg(4)), if isstruct(t)
        if isfield(t,'R'),E_tke_wrf_avg(4)=t.R; elseif isfield(t,'r'),E_tke_wrf_avg(4)=t.r; elseif isfield(t,'Corr'),E_tke_wrf_avg(4)=t.Corr; elseif isfield(t,'corr'),E_tke_wrf_avg(4)=t.corr; elseif ~isnan(Rtmp),E_tke_wrf_avg(4)=Rtmp; end
    elseif ~isnan(Rtmp), E_tke_wrf_avg(4)=Rtmp; end, end
if isnan(E_tke_wrf_avg(5)), if isstruct(t)
        if isfield(t,'R2'),E_tke_wrf_avg(5)=t.R2; elseif isfield(t,'r2'),E_tke_wrf_avg(5)=t.r2; elseif ~isnan(E_tke_wrf_avg(4)),E_tke_wrf_avg(5)=E_tke_wrf_avg(4).^2; elseif ~isnan(Rtmp),E_tke_wrf_avg(5)=Rtmp.^2; end
    else, if ~isnan(E_tke_wrf_avg(4)),E_tke_wrf_avg(5)=E_tke_wrf_avg(4).^2; elseif ~isnan(Rtmp),E_tke_wrf_avg(5)=Rtmp.^2; end, end, end
if isnan(E_tke_wrf_avg(6)), if isstruct(t)
        if isfield(t,'COR'),E_tke_wrf_avg(6)=t.COR; elseif isfield(t,'Corr'),E_tke_wrf_avg(6)=t.Corr; elseif isfield(t,'r'),E_tke_wrf_avg(6)=t.r; elseif ~isnan(E_tke_wrf_avg(4)),E_tke_wrf_avg(6)=E_tke_wrf_avg(4); elseif ~isnan(Rtmp),E_tke_wrf_avg(6)=Rtmp; end
    else, if ~isnan(E_tke_wrf_avg(4)),E_tke_wrf_avg(6)=E_tke_wrf_avg(4); elseif ~isnan(Rtmp),E_tke_wrf_avg(6)=Rtmp; end, end, end

% TKE（CFD 平均）
x = tke_cfd_avg_i; y = TKEo_avg; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); E_tke_cfd_avg = nan(1,6);
if isnumeric(t), tt=t(:).'; else, tt=[]; end
if ~isempty(tt), E_tke_cfd_avg(1:min(6,numel(tt)))=tt(1:min(6,numel(tt))); end
dx = x(m) - y(m); Rtmp = NaN; if nnz(m)>=2, C=corrcoef(x(m),y(m)); if size(C,1)>=2 && ~isnan(C(1,2)), Rtmp=C(1,2); end; end
if isnan(E_tke_cfd_avg(1)), if isstruct(t)
        if isfield(t,'MBE'),E_tke_cfd_avg(1)=t.MBE; elseif isfield(t,'mbe'),E_tke_cfd_avg(1)=t.mbe; elseif isfield(t,'Bias'),E_tke_cfd_avg(1)=t.Bias; elseif isfield(t,'bias'),E_tke_cfd_avg(1)=t.bias; else, E_tke_cfd_avg(1)=mean(dx,'omitnan'); end
    else, E_tke_cfd_avg(1)=mean(dx,'omitnan'); end, end
if isnan(E_tke_cfd_avg(2)), if isstruct(t)&&isfield(t,'MAE'),E_tke_cfd_avg(2)=t.MAE; elseif isstruct(t)&&isfield(t,'mae'),E_tke_cfd_avg(2)=t.mae; else, E_tke_cfd_avg(2)=mean(abs(dx),'omitnan'); end, end
if isnan(E_tke_cfd_avg(3)), if isstruct(t)&&isfield(t,'RMSE'),E_tke_cfd_avg(3)=t.RMSE; elseif isstruct(t)&&isfield(t,'rmse'),E_tke_cfd_avg(3)=t.rmse; else, E_tke_cfd_avg(3)=sqrt(mean(dx.^2,'omitnan')); end, end
if isnan(E_tke_cfd_avg(4)), if isstruct(t)
        if isfield(t,'R'),E_tke_cfd_avg(4)=t.R; elseif isfield(t,'r'),E_tke_cfd_avg(4)=t.r; elseif isfield(t,'Corr'),E_tke_cfd_avg(4)=t.Corr; elseif isfield(t,'corr'),E_tke_cfd_avg(4)=t.corr; elseif ~isnan(Rtmp),E_tke_cfd_avg(4)=Rtmp; end
    elseif ~isnan(Rtmp), E_tke_cfd_avg(4)=Rtmp; end, end
if isnan(E_tke_cfd_avg(5)), if isstruct(t)
        if isfield(t,'R2'),E_tke_cfd_avg(5)=t.R2; elseif isfield(t,'r2'),E_tke_cfd_avg(5)=t.r2; elseif ~isnan(E_tke_cfd_avg(4)),E_tke_cfd_avg(5)=E_tke_cfd_avg(4).^2; elseif ~isnan(Rtmp),E_tke_cfd_avg(5)=Rtmp.^2; end
    else, if ~isnan(E_tke_cfd_avg(4)),E_tke_cfd_avg(5)=E_tke_cfd_avg(4).^2; elseif ~isnan(Rtmp),E_tke_cfd_avg(5)=Rtmp.^2; end, end, end
if isnan(E_tke_cfd_avg(6)), if isstruct(t)
        if isfield(t,'COR'),E_tke_cfd_avg(6)=t.COR; elseif isfield(t,'Corr'),E_tke_cfd_avg(6)=t.Corr; elseif isfield(t,'r'),E_tke_cfd_avg(6)=t.r; elseif ~isnan(E_tke_cfd_avg(4)),E_tke_cfd_avg(6)=E_tke_cfd_avg(4); elseif ~isnan(Rtmp),E_tke_cfd_avg(6)=Rtmp; end
    else, if ~isnan(E_tke_cfd_avg(4)),E_tke_cfd_avg(6)=E_tke_cfd_avg(4); elseif ~isnan(Rtmp),E_tke_cfd_avg(6)=Rtmp; end, end, end

% TI（WRF 平均）
x = ti_wrf_avg_i; y = TIo_avg; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); E_ti_wrf_avg = nan(1,6);
if isnumeric(t), tt=t(:).'; else, tt=[]; end
if ~isempty(tt), E_ti_wrf_avg(1:min(6,numel(tt)))=tt(1:min(6,numel(tt))); end
dx = x(m) - y(m); Rtmp = NaN; if nnz(m)>=2, C=corrcoef(x(m),y(m)); if size(C,1)>=2 && ~isnan(C(1,2)), Rtmp=C(1,2); end; end
if isnan(E_ti_wrf_avg(1)), if isstruct(t)
        if isfield(t,'MBE'),E_ti_wrf_avg(1)=t.MBE; elseif isfield(t,'mbe'),E_ti_wrf_avg(1)=t.mbe; elseif isfield(t,'Bias'),E_ti_wrf_avg(1)=t.Bias; elseif isfield(t,'bias'),E_ti_wrf_avg(1)=t.bias; else, E_ti_wrf_avg(1)=mean(dx,'omitnan'); end
    else, E_ti_wrf_avg(1)=mean(dx,'omitnan'); end, end
if isnan(E_ti_wrf_avg(2)), if isstruct(t)&&isfield(t,'MAE'),E_ti_wrf_avg(2)=t.MAE; elseif isstruct(t)&&isfield(t,'mae'),E_ti_wrf_avg(2)=t.mae; else, E_ti_wrf_avg(2)=mean(abs(dx),'omitnan'); end, end
if isnan(E_ti_wrf_avg(3)), if isstruct(t)&&isfield(t,'RMSE'),E_ti_wrf_avg(3)=t.RMSE; elseif isstruct(t)&&isfield(t,'rmse'),E_ti_wrf_avg(3)=t.rmse; else, E_ti_wrf_avg(3)=sqrt(mean(dx.^2,'omitnan')); end, end
if isnan(E_ti_wrf_avg(4)), if isstruct(t)
        if isfield(t,'R'),E_ti_wrf_avg(4)=t.R; elseif isfield(t,'r'),E_ti_wrf_avg(4)=t.r; elseif isfield(t,'Corr'),E_ti_wrf_avg(4)=t.Corr; elseif isfield(t,'corr'),E_ti_wrf_avg(4)=t.corr; elseif ~isnan(Rtmp),E_ti_wrf_avg(4)=Rtmp; end
    elseif ~isnan(Rtmp), E_ti_wrf_avg(4)=Rtmp; end, end
if isnan(E_ti_wrf_avg(5)), if isstruct(t)
        if isfield(t,'R2'),E_ti_wrf_avg(5)=t.R2; elseif isfield(t,'r2'),E_ti_wrf_avg(5)=t.r2; elseif ~isnan(E_ti_wrf_avg(4)),E_ti_wrf_avg(5)=E_ti_wrf_avg(4).^2; elseif ~isnan(Rtmp),E_ti_wrf_avg(5)=Rtmp.^2; end
    else, if ~isnan(E_ti_wrf_avg(4)),E_ti_wrf_avg(5)=E_ti_wrf_avg(4).^2; elseif ~isnan(Rtmp),E_ti_wrf_avg(5)=Rtmp.^2; end, end, end
if isnan(E_ti_wrf_avg(6)), if isstruct(t)
        if isfield(t,'COR'),E_ti_wrf_avg(6)=t.COR; elseif isfield(t,'Corr'),E_ti_wrf_avg(6)=t.Corr; elseif isfield(t,'r'),E_ti_wrf_avg(6)=t.r; elseif ~isnan(E_ti_wrf_avg(4)),E_ti_wrf_avg(6)=E_ti_wrf_avg(4); elseif ~isnan(Rtmp),E_ti_wrf_avg(6)=Rtmp; end
    else, if ~isnan(E_ti_wrf_avg(4)),E_ti_wrf_avg(6)=E_ti_wrf_avg(4); elseif ~isnan(Rtmp),E_ti_wrf_avg(6)=Rtmp; end, end, end

% TI（CFD 平均）
x = ti_cfd_avg_i; y = TIo_avg; m = isfinite(x) & isfinite(y); t = calcE(x(m), y(m)); E_ti_cfd_avg = nan(1,6);
if isnumeric(t), tt=t(:).'; else, tt=[]; end
if ~isempty(tt), E_ti_cfd_avg(1:min(6,numel(tt)))=tt(1:min(6,numel(tt))); end
dx = x(m) - y(m); Rtmp = NaN; if nnz(m)>=2, C=corrcoef(x(m),y(m)); if size(C,1)>=2 && ~isnan(C(1,2)), Rtmp=C(1,2); end; end
if isnan(E_ti_cfd_avg(1)), if isstruct(t)
        if isfield(t,'MBE'),E_ti_cfd_avg(1)=t.MBE; elseif isfield(t,'mbe'),E_ti_cfd_avg(1)=t.mbe; elseif isfield(t,'Bias'),E_ti_cfd_avg(1)=t.Bias; elseif isfield(t,'bias'),E_ti_cfd_avg(1)=t.bias; else, E_ti_cfd_avg(1)=mean(dx,'omitnan'); end
    else, E_ti_cfd_avg(1)=mean(dx,'omitnan'); end, end
if isnan(E_ti_cfd_avg(2)), if isstruct(t)&&isfield(t,'MAE'),E_ti_cfd_avg(2)=t.MAE; elseif isstruct(t)&&isfield(t,'mae'),E_ti_cfd_avg(2)=t.mae; else, E_ti_cfd_avg(2)=mean(abs(dx),'omitnan'); end, end
if isnan(E_ti_cfd_avg(3)), if isstruct(t)&&isfield(t,'RMSE'),E_ti_cfd_avg(3)=t.RMSE; elseif isstruct(t)&&isfield(t,'rmse'),E_ti_cfd_avg(3)=t.rmse; else, E_ti_cfd_avg(3)=sqrt(mean(dx.^2,'omitnan')); end, end
if isnan(E_ti_cfd_avg(4)), if isstruct(t)
        if isfield(t,'R'),E_ti_cfd_avg(4)=t.R; elseif isfield(t,'r'),E_ti_cfd_avg(4)=t.r; elseif isfield(t,'Corr'),E_ti_cfd_avg(4)=t.Corr; elseif isfield(t,'corr'),E_ti_cfd_avg(4)=t.corr; elseif ~isnan(Rtmp),E_ti_cfd_avg(4)=Rtmp; end
    elseif ~isnan(Rtmp), E_ti_cfd_avg(4)=Rtmp; end, end
if isnan(E_ti_cfd_avg(5)), if isstruct(t)
        if isfield(t,'R2'),E_ti_cfd_avg(5)=t.R2; elseif isfield(t,'r2'),E_ti_cfd_avg(5)=t.r2; elseif ~isnan(E_ti_cfd_avg(4)),E_ti_cfd_avg(5)=E_ti_cfd_avg(4).^2; elseif ~isnan(Rtmp),E_ti_cfd_avg(5)=Rtmp.^2; end
    else, if ~isnan(E_ti_cfd_avg(4)),E_ti_cfd_avg(5)=E_ti_cfd_avg(4).^2; elseif ~isnan(Rtmp),E_ti_cfd_avg(5)=Rtmp.^2; end, end, end
if isnan(E_ti_cfd_avg(6)), if isstruct(t)
        if isfield(t,'COR'),E_ti_cfd_avg(6)=t.COR; elseif isfield(t,'Corr'),E_ti_cfd_avg(6)=t.Corr; elseif isfield(t,'r'),E_ti_cfd_avg(6)=t.r; elseif ~isnan(E_ti_cfd_avg(4)),E_ti_cfd_avg(6)=E_ti_cfd_avg(4); elseif ~isnan(Rtmp),E_ti_cfd_avg(6)=Rtmp; end
    else, if ~isnan(E_ti_cfd_avg(4)),E_ti_cfd_avg(6)=E_ti_cfd_avg(4); elseif ~isnan(Rtmp),E_ti_cfd_avg(6)=Rtmp; end, end, end
% ================= 平均误差 END =================


% —— 平均廓线绘图（4 张图）
figure(9001); clf; hold on; grid on; box on;
plot(um_wrf_avg_i, z_obs, '-o', 'Color', c1, 'LineWidth',1.5, 'MarkerSize',4);
plot(um_cfd_avg_i, z_obs, '-s', 'Color', c2, 'LineWidth',1.5, 'MarkerSize',4);
plot(Uo_avg,       z_obs, mk,   'MarkerFaceColor','k', 'MarkerSize',5);
xlabel('Wind speed (m/s)'); ylabel('Height (m)');
title('Wind speed profile — BJT 15:20–16:00 mean'); legend('WRF','CFD','Obs','Location','best'); set(gca,'YDir','normal');

figure(9002); clf; hold on; grid on; box on;
plot(dir_wrf_avg_i, z_obs, '-o', 'Color', c1, 'LineWidth',1.5, 'MarkerSize',4);
plot(dir_cfd_avg_i, z_obs, '-s', 'Color', c2, 'LineWidth',1.5, 'MarkerSize',4);
plot(Do_avg,        z_obs, mk,  'MarkerFaceColor','k', 'MarkerSize',5);
xlabel('Wind direction (deg, shifted)'); ylabel('Height (m)'); xlim([0 360]);
title('Wind direction (shifted) — BJT 15:20–16:00 mean'); legend('WRF','CFD','Obs','Location','best'); set(gca,'YDir','normal');

figure(9003); clf; hold on; grid on; box on;
plot(tke_wrf_avg_i, z_obs, '-o', 'Color', c1, 'LineWidth',1.5, 'MarkerSize',4);
plot(tke_cfd_avg_i, z_obs, '-s', 'Color', c2, 'LineWidth',1.5, 'MarkerSize',4);
plot(TKEo_avg,      z_obs, mk,  'MarkerFaceColor','k', 'MarkerSize',5);
xlabel('TKE (m^2/s^2)'); ylabel('Height (m)');
title('TKE profile — BJT 15:20–16:00 mean'); legend('WRF','CFD','Obs','Location','best'); set(gca,'YDir','normal');

figure(9004); clf; hold on; grid on; box on;
plot(ti_wrf_avg_i, z_obs, '-o', 'Color', c1, 'LineWidth',1.5, 'MarkerSize',4);
plot(ti_cfd_avg_i, z_obs, '-s', 'Color', c2, 'LineWidth',1.5, 'MarkerSize',4);
plot(TIo_avg,       z_obs, mk,  'MarkerFaceColor','k', 'MarkerSize',5);
xlabel('TI (-)'); ylabel('Height (m)');
title('TI profile — BJT 15:20–16:00 mean'); legend('WRF','CFD','Obs','Location','best'); set(gca,'YDir','normal');

%% ------------------- 打印误差结果（每 10min 和 平均） -------------------
fprintf('\n=== Wind Speed Errors [MBE MAE RMSE R R2 COR] — WRF ===\n');
for i=1:5, fprintf('%s : %8.3f %8.3f %8.3f %8.3f %8.3f %8.3f\n', labels5{i}, E_ws_wrf(i,:)); end
fprintf('AVG(15:20-16:00): %8.3f %8.3f %8.3f %8.3f %8.3f %8.3f\n', E_ws_wrf_avg);

fprintf('\n=== Wind Speed Errors [MBE MAE RMSE R R2 COR] — CFD ===\n');
for i=1:5, fprintf('%s : %8.3f %8.3f %8.3f %8.3f %8.3f %8.3f\n', labels5{i}, E_ws_cfd(i,:)); end
fprintf('AVG(15:20-16:00): %8.3f %8.3f %8.3f %8.3f %8.3f %8.3f\n', E_ws_cfd_avg);

fprintf('\n=== Wind Direction(shifted) Errors [MBE MAE RMSE R R2 COR] — WRF ===\n');
for i=1:5, fprintf('%s : %8.3f %8.3f %8.3f %8.3f %8.3f %8.3f\n', labels5{i}, E_wd_wrf(i,:)); end
fprintf('AVG(15:20-16:00): %8.3f %8.3f %8.3f %8.3f %8.3f %8.3f\n', E_wd_wrf_avg);

fprintf('\n=== Wind Direction(shifted) Errors [MBE MAE RMSE R R2 COR] — CFD ===\n');
for i=1:5, fprintf('%s : %8.3f %8.3f %8.3f %8.3f %8.3f %8.3f\n', labels5{i}, E_wd_cfd(i,:)); end
fprintf('AVG(15:20-16:00): %8.3f %8.3f %8.3f %8.3f %8.3f %8.3f\n', E_wd_cfd_avg);

fprintf('\n=== TKE Errors [MBE MAE RMSE R R2 COR] — WRF ===\n');
for i=1:5, fprintf('%s : %8.3f %8.3f %8.3f %8.3f %8.3f %8.3f\n', labels5{i}, E_tke_wrf(i,:)); end
fprintf('AVG(15:20-16:00): %8.3f %8.3f %8.3f %8.3f %8.3f %8.3f\n', E_tke_wrf_avg);

fprintf('\n=== TKE Errors [MBE MAE RMSE R R2 COR] — CFD ===\n');
for i=1:5, fprintf('%s : %8.3f %8.3f %8.3f %8.3f %8.3f %8.3f\n', labels5{i}, E_tke_cfd(i,:)); end
fprintf('AVG(15:20-16:00): %8.3f %8.3f %8.3f %8.3f %8.3f %8.3f\n', E_tke_cfd_avg);

fprintf('\n=== TI Errors [MBE MAE RMSE R R2 COR] — WRF ===\n');
for i=1:5, fprintf('%s : %8.4f %8.4f %8.4f %8.4f %8.4f %8.4f\n', labels5{i}, E_ti_wrf(i,:)); end
fprintf('AVG(15:20-16:00): %8.4f %8.4f %8.4f %8.4f %8.4f %8.4f\n', E_ti_wrf_avg);

fprintf('\n=== TI Errors [MBE MAE RMSE R R2 COR] — CFD ===\n');
for i=1:5, fprintf('%s : %8.4f %8.4f %8.4f %8.4f %8.4f %8.4f\n', labels5{i}, E_ti_cfd(i,:)); end
fprintf('AVG(15:20-16:00): %8.4f %8.4f %8.4f %8.4f %8.4f %8.4f\n', E_ti_cfd_avg);

%% ------------------- 导出：每 10min 未插值原始剖线（WRF/CFD/OBS） -------------------
% 工具：拼表并写出（不定义函数，直接写）
header = ['Height', labels5];

% —— WRF
C = cell(nlev+1, 1+5); C(1,:) = header; C(2:end,1) = num2cell(H_wrf(:));
C(2:end,2:end) = num2cell(WRF_Umag_raw);
try, writecell(C, 'raw_wrf_10min_windspeed.csv'); catch, xlswrite('raw_wrf_10min_windspeed.xlsx', C); end

C = cell(nlev+1, 1+5); C(1,:) = header; C(2:end,1) = num2cell(H_wrf(:));
C(2:end,2:end) = num2cell(WRF_DIRs_raw);
try, writecell(C, 'raw_wrf_10min_winddir_shifted.csv'); catch, xlswrite('raw_wrf_10min_winddir_shifted.xlsx', C); end

C = cell(nlev+1, 1+5); C(1,:) = header; C(2:end,1) = num2cell(H_wrf(:));
C(2:end,2:end) = num2cell(WRF_TKE_raw);
try, writecell(C, 'raw_wrf_10min_tke.csv'); catch, xlswrite('raw_wrf_10min_tke.xlsx', C); end

C = cell(nlev+1, 1+5); C(1,:) = header; C(2:end,1) = num2cell(H_wrf(:));
C(2:end,2:end) = num2cell(WRF_TI_raw);
try, writecell(C, 'raw_wrf_10min_ti.csv'); catch, xlswrite('raw_wrf_10min_ti.xlsx', C); end

% —— CFD
% —— CFD（仅 1 列）
header_cfd = {'Height', 'CFD_10min_1190'};

C = cell(ncfd+1, 2); C(1,:) = header_cfd; C(2:end,1) = num2cell(H_cfd(:));
C(2:end,2) = num2cell(CFD_Umag_raw);
try
    writecell(C, 'raw_cfd_10min_windspeed.csv');
catch
    xlswrite('raw_cfd_10min_windspeed.xlsx', C);
end

C = cell(ncfd+1, 2); C(1,:) = header_cfd; C(2:end,1) = num2cell(H_cfd(:));
C(2:end,2) = num2cell(CFD_DIRs_raw);
try
    writecell(C, 'raw_cfd_10min_winddir_shifted.csv');
catch
    xlswrite('raw_cfd_10min_winddir_shifted.xlsx', C);
end

C = cell(ncfd+1, 2); C(1,:) = header_cfd; C(2:end,1) = num2cell(H_cfd(:));
C(2:end,2) = num2cell(CFD_TKE_raw);
try
    writecell(C, 'raw_cfd_10min_tke.csv');
catch
    xlswrite('raw_cfd_10min_tke.xlsx', C);
end

C = cell(ncfd+1, 2); C(1,:) = header_cfd; C(2:end,1) = num2cell(H_cfd(:));
C(2:end,2) = num2cell(CFD_TI_raw);
try
    writecell(C, 'raw_cfd_10min_ti.csv');
catch
    xlswrite('raw_cfd_10min_ti.xlsx', C);
end


% —— OBS
C = cell(numel(z_obs)+1, 1+5); C(1,:) = header; C(2:end,1) = num2cell(z_obs(:));
C(2:end,2:end) = num2cell(OBS_U_raw);
try, writecell(C, 'raw_obs_10min_windspeed.csv'); catch, xlswrite('raw_obs_10min_windspeed.xlsx', C); end

C = cell(numel(z_obs)+1, 1+5); C(1,:) = header; C(2:end,1) = num2cell(z_obs(:));
C(2:end,2:end) = num2cell(OBS_DIRs_raw);
try, writecell(C, 'raw_obs_10min_winddir_shifted.csv'); catch, xlswrite('raw_obs_10min_winddir_shifted.xlsx', C); end

C = cell(numel(z_obs)+1, 1+5); C(1,:) = header; C(2:end,1) = num2cell(z_obs(:));
C(2:end,2:end) = num2cell(OBS_TKE_raw);
try, writecell(C, 'raw_obs_10min_tke.csv'); catch, xlswrite('raw_obs_10min_tke.xlsx', C); end

C = cell(numel(z_obs)+1, 1+5); C(1,:) = header; C(2:end,1) = num2cell(z_obs(:));
C(2:end,2:end) = num2cell(OBS_TI_raw);
try, writecell(C, 'raw_obs_10min_ti.csv'); catch, xlswrite('raw_obs_10min_ti.xlsx', C); end

C = cell(numel(z_obs)+1, 1+5);
C(1,:) = ['Height', labels5];
C(2:end,1) = num2cell(z_obs(:));
C(2:end,2:end) = num2cell(OBS_Ustd_raw);
try
    writecell(C, 'raw_obs_10min_ustd.csv');
catch
    xlswrite('raw_obs_10min_ustd.xlsx', C);
end
