clc;
folderPath = 'K:\convert_to_mat'; 
rfFiles = dir(fullfile(folderPath, '*.eye'));

for i = 1:length(rfFiles)
    [~, fileName, ~] = fileparts(rfFiles(i).name);
    rfFilePath = fullfile(folderPath, rfFiles(i).name);
    
    % Read the binary data from the .eye file and convert to int16
    fileID = fopen(rfFilePath, 'r');
    rfData = fread(fileID, 'int16');
    fclose(fileID);

    header = rfData(1:1024);
    depth = header(9);
    disp(['Original depth: ', num2str(depth)]);
    rfData = rfData(1024:end);
    
    % Resample the RF data by an upsampling factor of 2.5
    upFactor = 5;    
    downFactor = 2;  
    rfDataResampled = resample(rfData, upFactor, downFactor);
   
    newDepth = round(depth * upFactor / downFactor);
    disp(['New depth after resampling: ', num2str(newDepth)]);
    
    % Calculate the number of values to keep
    numValuesToKeep = 192 * depth;

    % Truncate the RF data if it exceeds the number of values to keep
    if length(rfDataResampled) > numValuesToKeep
        rfDataResampled = rfDataResampled(1:numValuesToKeep);
    end
    
    % Reshape the RF data into a 2D array (Depth x Scanline)
    rfData2D = reshape(rfDataResampled, [depth, 192]);
    
    matFilePath = fullfile(folderPath, [fileName, '.mat']);
    save(matFilePath, 'rfData2D');
end

disp('Conversion complete!');
