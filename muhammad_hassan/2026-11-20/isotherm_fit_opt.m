function opt = isotherm_fit_opt(isotherm_model, loading_data, Pressure)
    %% Function variables
    num_param_vector = [2, 4];
    UL_COMMON = 50;           
    UL_LANG_CONSTANT = 10;
    SAT_LOADING_GUESS = max(loading_data, [], "all");
    LANG_CONST_GUESS = 1e-10;
    EXPONENT_GUESS = 1.0;

    % Get guesses for saturation loading and langmuir constant
    if (nargin==3) && length(loading_data)>1 
        [Q_SAT, K_LANG] = get_guess(loading_data, Pressure);
        if ~isnan(Q_SAT)
            SAT_LOADING_GUESS = Q_SAT;
        end
        if ~isnan(K_LANG)
            LANG_CONST_GUESS = K_LANG;
        end
    end

    %% Isotherm options structure based on the chosen isotherm model
    switch(isotherm_model)
        case 'SS-Langmuir'
            opt.fun = @SS_Langmuir;
            opt.num_params = num_param_vector(1); 
            % Lower Bounds
            opt.lb = zeros(1, opt.num_params);
            % Upper Bounds
            opt.ub = UL_COMMON .* ones(1, opt.num_params);
            opt.ub(2) = UL_LANG_CONSTANT;       % Upper bound for langmuir constant b 
            opt.guess = [SAT_LOADING_GUESS, LANG_CONST_GUESS];
            opt.T_flag = 1;
            opt.p_sat = 0;

        case 'DS-Langmuir'
            opt.fun = @DS_Langmuir;
            opt.num_params = num_param_vector(2);
            % Lower Bounds
            opt.lb = zeros(1, opt.num_params); 
            % Upper Bounds
            opt.ub = UL_COMMON .* ones(1, opt.num_params);
            opt.ub([2, 4]) = UL_LANG_CONSTANT;  % Upper bound for langmuir constant b and d
            opt.guess = [0.90*SAT_LOADING_GUESS, LANG_CONST_GUESS,... 
                         0.10*SAT_LOADING_GUESS, 0.5*LANG_CONST_GUESS];
            opt.T_flag = 1;
            opt.p_sat = 0;

        otherwise
            error('Invalid isotherm model: %s', isotherm_model);
    end

    opt.name = isotherm_model;
    %
    %% Miscelleneous Functions
    % SS-Langmuir
    function loading = SS_Langmuir(params, P)
        loading = (params(1)*params(2).*P) ./ (1+params(2).*P);
    end
    
    % DS-Langmuir
    function loading = DS_Langmuir(params, P)
        loading = (params(1)*params(2).*P) ./ (1+params(2).*P)... 
                + (params(3)*params(4).*P) ./ (1+params(4).*P);
    end
    %
    %% Function to calculate initial guesses for saturation loading and Langmuir constant
    function [sat_loading_guess, langmuir_constant_guess] = get_guess(loading_data, pressure_data)
        try 
            % Check whether loading data is of single isotherm or multiple
            % isotherm
            [~, col] = size(loading_data);
            if col > 1
                [~, idx] = max(loading_data, [], "all");
                [~, max_val_col] = ind2sub(size(loading_data), idx);

                % Get loading column corresponding to max value
                loading_data = loading_data(:, max_val_col);
                pressure_data = pressure_data(:, max_val_col);    
            end
            
            % Remvoing zero-values entries
            [idx_ret, ~] = find(loading_data~=0.0);
            loading_data = loading_data(idx_ret);
            pressure_data = pressure_data(idx_ret);
            
            data_matrix = sortrows(horzcat(loading_data, pressure_data), 1, "ascend");
            loading_data = data_matrix(:, 1);
            pressure_data = data_matrix(:, 2);
            [~, idx_max] = max(loading_data);
             
            sat_loading_guess = mean(loading_data(idx_max-4:idx_max));
            % K_H = (loading_data(4)-loading_data(1))./ (pressure_data(4)-pressure_data(1));
            K_H = loading_data(1:4)'/pressure_data(1:4)';
            langmuir_constant_guess = K_H / sat_loading_guess;
        catch
            sat_loading_guess = NaN;
            langmuir_constant_guess = NaN;
        end
    end
    %
end