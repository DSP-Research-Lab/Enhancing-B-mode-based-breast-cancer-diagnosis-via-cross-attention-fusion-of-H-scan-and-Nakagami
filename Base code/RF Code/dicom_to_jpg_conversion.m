% Robust DICOM to JPG batch converter & renamer with error skip and resume
clc;
main_folder = uigetdir('', 'Select the main folder containing subfolders');
if isequal(main_folder, 0)
    disp('User cancelled.');
    return;
end

subfolders = dir(main_folder);
subfolders = subfolders([subfolders.isdir] & ~ismember({subfolders.name}, {'.', '..'}));

% === OPTIONAL: Set where to resume ===
% Change this to the index of the subfolder to start from (e.g., 42 if "M813214" was last processed)
start_idx = 1286; % Default: start from the beginning


for s = start_idx:length(subfolders)
    subfolder_path = fullfile(main_folder, subfolders(s).name);
    subfolder_name = subfolders(s).name;

    dicom_files = dir(fullfile(subfolder_path, '*.dcm'));
    jpg_files   = dir(fullfile(subfolder_path, '*.jpg'));
    converted = false;

    if ~isempty(dicom_files)
        for i = 1:length(dicom_files)
            dcm_file = fullfile(subfolder_path, dicom_files(i).name);
            jpg_filename = sprintf('%s_%d.jpg', subfolder_name, i);
            jpg_file = fullfile(subfolder_path, jpg_filename);

            try
                img = double(dicomread(dcm_file));
                img_norm = (img - min(img(:))) / (max(img(:)) - min(img(:)));
                img_uint8 = uint8(img_norm * 255);
                imwrite(img_uint8, jpg_file);
                delete(dcm_file);
                converted = true;
            catch ME
                fprintf('SKIPPED BROKEN DICOM: %s | Reason: %s\n', dcm_file, ME.message);
                continue;
            end
        end

        % After conversion, rename all jpgs
        jpg_files = dir(fullfile(subfolder_path, '*.jpg'));
        for j = 1:length(jpg_files)
            old_jpg = fullfile(subfolder_path, jpg_files(j).name);
            new_jpg = fullfile(subfolder_path, sprintf('%s_%d.jpg', subfolder_name, j));
            if ~strcmp(old_jpg, new_jpg)
                movefile(old_jpg, new_jpg);
            end
        end

    else
        % Only JPGs present: just rename
        for j = 1:length(jpg_files)
            old_jpg = fullfile(subfolder_path, jpg_files(j).name);
            new_jpg = fullfile(subfolder_path, sprintf('%s_%d.jpg', subfolder_name, j));
            if ~strcmp(old_jpg, new_jpg)
                movefile(old_jpg, new_jpg);
            end
        end
    end

    disp(['Processed subfolder: ' subfolder_name]);
end

disp('Batch processing completed!');
