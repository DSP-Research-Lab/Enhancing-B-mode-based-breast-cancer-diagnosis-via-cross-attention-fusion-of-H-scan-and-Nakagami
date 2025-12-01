clc;
clear;

input_folder = uigetdir('', 'Select the folder containing the .mat files');
if input_folder == 0
    disp('No folder selected.');
    return;
end

file_list = dir(fullfile(input_folder, '*.mat'));

block_size = [24, 24];
winWidth = block_size(2);
winHeight = block_size(1);

for idx = 1:length(file_list)
    mat_file = file_list(idx).name;
    base_name = strrep(mat_file, '.mat', '');
    mat_path = fullfile(input_folder, mat_file);
    
    % Load .mat file (automatically get all variables)
    S = load(mat_path);
    vars = fieldnames(S);
    
    % Find the first variable that is a 2D numeric matrix
    matrix = [];
    for v = 1:numel(vars)
        tmp = S.(vars{v});
        if isnumeric(tmp) && ismatrix(tmp)
            matrix = tmp;
            break;
        end
    end
    
    if isempty(matrix)
        disp(['No 2D matrix found in ', mat_file]);
        continue;
    end

    matrix = double(matrix); % <--- add this line
    matrix = matrix - mean(matrix(:));
    envelope_data = abs(hilbert(matrix));

    padded_data = padarray(envelope_data, [winHeight/2, winWidth/2], 'replicate');  
    resX = 1:1:size(padded_data, 2) - winWidth;
    resY = 1:1:size(padded_data, 1) - winHeight;
    shapeImg = zeros(length(resY), length(resX)); 

    threshold = prctile(envelope_data(:), 95);

    for y = 1:length(resY)
        for x = 1:length(resX)
            sampleData = padded_data(resY(y):resY(y)+winHeight-1, resX(x):resX(x)+winWidth-1);
            sampleData = sampleData(sampleData <= threshold); 
            if isempty(sampleData)
                shapeImg(y, x) = NaN;
                continue;
            end
            sampleDataNormalized = sampleData - min(sampleData(:));
            max_val = max(sampleDataNormalized(:));
            if max_val == 0
                sampleDataNormalized = ones(size(sampleDataNormalized));
            else
                sampleDataNormalized = (sampleDataNormalized ./ max_val) * 999 + 1;
            end
            if isempty(sampleDataNormalized) || all(sampleDataNormalized(:) <= 0)
                shapeImg(y, x) = NaN;
                continue;
            end
            phat = gamfit(sampleDataNormalized(:).^2);
            shapeImg(y, x) = phat(1);
        end
    end

    % Save PNG image (no figure shown)
    png_name = fullfile(input_folder, [base_name '.png']);
    imwrite(mat2gray(shapeImg), jet(256), png_name);
    disp(['Saved image: ' png_name]);
end

disp('All files processed.');
