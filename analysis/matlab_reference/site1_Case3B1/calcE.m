function Re = calcE(dataCalc, dataReal, varargin)
% 误差指标：SSE/MSE/RMSE/MAE/MBE(Bias)/R(r)/Corr/COR/R2/(R2_reg)
% 用法：Re = calcE(x, y);                  % 静默
%       Re = calcE(x, y, 'verbose');       % 同时打印关键指标

    narginchk(2,3);
    verbose = (nargin==3) && ischar(varargin{1}) && strcmpi(varargin{1},'verbose');

    % ---- 向量化并去 NaN 配对 ----
    x = dataCalc(:); y = dataReal(:);
    m = isfinite(x) & isfinite(y);
    x = x(m); y = y(m);
    n = numel(y);

    if n==0
        Re = struct('SSE',NaN,'MSE',NaN,'RMSE',NaN,'MAE',NaN, ...
                    'MBE',NaN,'Bias',NaN,'R2',NaN,'R2_reg',NaN, ...
                    'R',NaN,'r',NaN,'Corr',NaN,'COR',NaN);
        if verbose, disp('有效样本数为 0'); end
        return
    end

    % ---- 差值 ----
    d = x - y;

    % ---- 误差量 ----
    Re.SSE  = sum(d.^2);
    Re.MSE  = Re.SSE / n;
    Re.RMSE = sqrt(Re.MSE);
    Re.MAE  = mean(abs(d));
    Re.MBE  = mean(d);        % Mean Bias Error
    Re.Bias = Re.MBE;         % 兼容外部字段名

    % ---- R2（相对于观测均值；可能为负）----
    SStot = sum( (y - mean(y)).^2 );
    if SStot>0
        Re.R2 = 1 - Re.SSE / SStot;
    else
        Re.R2 = NaN;
    end

    % ---- Pearson 相关 ----
    sx = std(x,0); sy = std(y,0);
    if sx>0 && sy>0 && n>=2
        Re.R = ((x-mean(x))'*(y-mean(y))) / ((n-1)*sx*sy);  % 与 corr(x,y) 等价
    else
        Re.R = NaN;
    end
    Re.r    = Re.R;     % 兼容
    Re.Corr = Re.R;     % 兼容
    Re.COR  = Re.R;     % 兼容（你原来用的全大写）

    % ---- 可选：带截距回归的 R2（常用统计定义）----
    if n>=2
        X = [ones(n,1) x];
        beta = X \ y;
        yhat = X*beta;
        SSres = sum((y - yhat).^2);
        SStot2 = sum((y - mean(y)).^2);
        Re.R2_reg = (SStot2>0) * (1 - SSres/SStot2) + (SStot2==0)*NaN;
    else
        Re.R2_reg = NaN;
    end

    if verbose
        fprintf('残差平方和(SSE): %g\n', Re.SSE);
        fprintf('均方差(MSE): %g\n',  Re.MSE);
        fprintf('均方根差(RMSE): %g\n',Re.RMSE);
        fprintf('平均绝对误差(MAE): %g\n',Re.MAE);
        fprintf('平均偏差(MBE): %g\n',   Re.MBE);
        fprintf('决定系数R方(R2): %g\n', Re.R2);
        fprintf('Pearson相关系数(R): %g\n',Re.R);
    end
end
