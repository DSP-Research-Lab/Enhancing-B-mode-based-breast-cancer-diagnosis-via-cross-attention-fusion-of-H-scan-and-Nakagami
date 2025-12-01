clc;
clear all;

% Load data
[file, path] = uigetfile('*.mat', 'Select a .mat file');
if isequal(file, 0)
    disp('User canceled the file selection.');
else
    data = load(fullfile(path, file));  % Load the file using the full path
    if isfield(data, 'rfData2D')
        rf_data = data.rfData2D;  % Access the rfData2D variable
        disp('File loaded successfully.');

        % Preprocessing: Remove DC component and apply envelope detection
        rf_data = rf_data - mean(rf_data, 1);
        envelope_data = abs(hilbert(rf_data));

        disp('Envelope data computed successfully.');
    else
        disp('The variable "rfData2D" was not found in the selected file.');
    end
end

% Parameters for windowing and block processing
block_size = [24,24];  % Define block size
stepX = 1;  % Step size in X direction for block iteration
stepY = 1;  % Step size in Y direction for block iteration
winWidth = block_size(2);  % Window width for block processing
winHeight = block_size(1);  % Window height for block processing

% Padding the envelope data
[rows, cols] = size(envelope_data);
padded_data = padarray(envelope_data, [winHeight/2, winWidth/2], 'replicate');  % Padding edges

% Compute Nakagami m parameter
resX = 1:stepX:size(padded_data,2)-winWidth;
resY = 1:stepY:size(padded_data,1)-winHeight;

shapeImg = zeros(length(resY), length(resX));   % Image for Nakagami m (shape parameter)

% Apply a threshold to the intensity values to remove extreme noise
threshold = prctile(envelope_data(:), 95);

% Loop over each block in the padded data
for y = 1:length(resY)
    for x = 1:length(resX)
        % Extract the current block from the padded envelope data
        sampleData = padded_data(resY(y):resY(y)+winHeight-1, resX(x):resX(x)+winWidth-1);
        
        % Apply the threshold to the sample data to remove values above the 95th percentile
        idx = find(sampleData <= threshold);
        sampleData = sampleData(idx);  % Filter the sample data based on threshold

        % Normalize the sample data (optional but common in signal processing)
        sampleDataNormalized = sampleData - min(sampleData(:));  % Shift data to start from zero
        sampleDataNormalized = (sampleDataNormalized ./ max(sampleDataNormalized(:))) * 999 + 1;  % Normalize to [1, 1000]
        
        % Perform the Nakagami parameter fitting using `gamfit` (gamma distribution fitting)
        phat = gamfit(sampleDataNormalized(:).^2);  % Fit gamma distribution on squared sample data
        
        % Store the estimated Nakagami m parameter
        shapeImg(y, x) = phat(1);  % m (shape parameter)
    end
end

% Display Nakagami m-parameter Image (shape parameter) with jet colormap
figure;
imagesc(shapeImg);
colormap('jet');
axis off;  % Hide axis
set(gca, 'XColor', 'none', 'YColor', 'none');  % Remove all axis elements
