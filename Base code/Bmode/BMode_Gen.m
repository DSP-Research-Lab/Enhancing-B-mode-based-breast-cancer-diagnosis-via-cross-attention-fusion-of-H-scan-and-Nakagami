clc; close all; clear;

folderPath = 'K:\convert_to_mat';

matFiles = dir(fullfile(folderPath, '*.mat'));


for i = 1:length(matFiles)
    [~, fileName, ~] = fileparts(matFiles(i).name);
    matFilePath = fullfile(folderPath, matFiles(i).name);
    
    data = load(matFilePath);
    rfData2D = data.rfData2D;
  
    envelope_image = 20 * log10(abs(hilbert(rfData2D)));
    % envelope_image = mat2gray(envelope_image);
    figure;
    imagesc(envelope_image);
    colormap(gray);
    set(gca, 'XTickLabel', []);
    set(gca, 'YTickLabel', []);
    axis tight;
    set(gca, 'LooseInset', get(gca, 'TightInset'));
    set(gca,'CLim',[40 80]);

    outputFilePath = fullfile(folderPath, [fileName, '.bmp']);
    saveas(gcf, outputFilePath);
    close(gcf);
end

disp('B-mode image conversion complete!');