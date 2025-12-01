clc;
clear all;

% Select the folder containing .mat files
folder_path = uigetdir('', 'Select the folder containing .mat files');
if folder_path == 0
    disp('User canceled the folder selection.');
    return;
end

% Get list of all .mat files in the folder
mat_files = dir(fullfile(folder_path, '*.mat'));

% Parameters for windowing and block processing
block_size = [24, 24];  
stepX = 1;  
stepY = 1;  
winWidth = block_size(2);  
winHeight = block_size(1);  

% Loop through each .mat file
for k = 1:length(mat_files)
    % Load data from current .mat file
    file_path = fullfile(folder_path, mat_files(k).name);
    data = load(file_path);
    if isfield(data, 'rfData2D')
        rf_data = data.rfData2D;  
        disp(['Processing file: ', mat_files(k).name]);

        % Preprocessing: Remove DC component and apply envelope detection
        rf_data = rf_data - mean(rf_data, 1);
        envelope_data = abs(hilbert(rf_data));

        % Padding the envelope data
        [rows, cols] = size(envelope_data);
        padded_data = padarray(envelope_data, [winHeight/2, winWidth/2], 'replicate');  

        % Compute Nakagami m parameter
        resX = 1:stepX:size(padded_data, 2) - winWidth;
        resY = 1:stepY:size(padded_data, 1) - winHeight;
        shapeImg = zeros(length(resY), length(resX)); 

        % Apply a threshold to the intensity values to remove extreme noise
        threshold = prctile(envelope_data(:), 95);

        % Loop over each block in the padded data
        for y = 1:length(resY)
            for x = 1:length(resX)
                sampleData = padded_data(resY(y):resY(y)+winHeight-1, resX(x):resX(x)+winWidth-1);

                % Apply threshold to remove extreme values
                sampleData = sampleData(sampleData <= threshold); 

                % Normalize the sample data
                sampleDataNormalized = sampleData - min(sampleData(:));  
                sampleDataNormalized = (sampleDataNormalized ./ max(sampleDataNormalized(:))) * 999 + 1;

                % Perform Nakagami parameter fitting
                phat = gamfit(sampleDataNormalized(:).^2);  
                shapeImg(y, x) = phat(1);  % m (shape parameter)
            end
        end

        % Create and save the image without borders, axis, or colorbar
        figure('Visible', 'off');
        imagesc(shapeImg);
        colormap('jet');
        axis off;  
        set(gca, 'XColor', 'none', 'YColor', 'none', 'Position', [0 0 1 1]);

        % Save image as .bmp with the same name as .mat file
        [~, name, ~] = fileparts(mat_files(k).name);
        saveas(gcf, fullfile(folder_path, [name, '.bmp']));
        close(gcf);
    else
        disp(['The variable "rfData2D" was not found in ', mat_files(k).name]);
    end
end

disp('Processing and saving images completed.');
