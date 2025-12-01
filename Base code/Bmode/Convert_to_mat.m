clc;
folderPath = 'K:\convert_to_mat'; 
rfFiles = dir(fullfile(folderPath, '*.rf'));

for i = 1:length(rfFiles)
    [~, fileName, ~] = fileparts(rfFiles(i).name);
    rfFilePath = fullfile(folderPath, rfFiles(i).name);
    
    % Read the binary data from the .rf file and convert to int16
    fileID = fopen(rfFilePath, 'r');
    rfData = fread(fileID, 'int16');
    fclose(fileID);

    header = rfData(1:38);
    depth = header(7);
    disp(['Original depth: ', num2str(depth)]);
    rfData = rfData(39:end);
    
    % Reshape the RF data into a 2D array (Depth x Scanline)
    scanline = 128;
    rfData2D = reshape(rfData, [depth, scanline]);
    
    % Save the reshaped data into a .mat file with "_org" appended to the filename
    matFilePath = fullfile(folderPath, [fileName, '_org.mat']);
    save(matFilePath, 'rfData2D');
end

disp('Conversion complete!');


