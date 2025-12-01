% Prompt user to select the main folder
main_folder = uigetdir('', 'Select the main folder containing subfolders');
if isequal(main_folder, 0)
    disp('User cancelled.');
    return;
end

% Create the 3 target folders inside main_folder
less_than_4 = fullfile(main_folder, 'less than 4');
more_than_4 = fullfile(main_folder, 'more than 4');
exact_4     = fullfile(main_folder, 'exact 4');

if ~exist(less_than_4, 'dir'), mkdir(less_than_4); end
if ~exist(more_than_4, 'dir'), mkdir(more_than_4); end
if ~exist(exact_4,     'dir'), mkdir(exact_4);     end

% List all subfolders in main_folder (ignore . and .. and the 3 new folders)
subfolders = dir(main_folder);
subfolders = subfolders([subfolders.isdir]);
exclude_names = {'.', '..', 'less than 4', 'more than 4', 'exact 4'};
subfolders = subfolders(~ismember({subfolders.name}, exclude_names));

for i = 1:length(subfolders)
    subfolder_name = subfolders(i).name;
    subfolder_path = fullfile(main_folder, subfolder_name);
    
    % Count the number of jpg files in this subfolder
    jpg_files = dir(fullfile(subfolder_path, '*.jpg'));
    num_jpg = numel(jpg_files);
    
    if num_jpg < 4
        dest_folder = less_than_4;
    elseif num_jpg > 4
        dest_folder = more_than_4;
    elseif num_jpg == 4
        dest_folder = exact_4;
    else
        % Should never happen
        continue;
    end
    
    target_path = fullfile(dest_folder, subfolder_name);
    [success, msg, msgid] = movefile(subfolder_path, target_path);
    if success
        fprintf('Moved "%s" to "%s" (jpg count: %d)\n', subfolder_name, dest_folder, num_jpg);
    else
        fprintf('Failed to move "%s": %s\n', subfolder_name, msg);
    end
end

disp('Categorization completed!');
