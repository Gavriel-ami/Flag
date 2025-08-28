import os
import pandas as pd
from datetime import datetime

from read_until_empty_row import read_until_first_empty_row
from datetime import datetime

def get_df(folder_name):
    #### get the df  - df_old #######
    # Specify the folder name and the file name
    file_name = f'{folder_name}_Batch_Control.xlsx'
    print(file_name)
    file_path = os.path.join(folder_name, file_name)
    df = read_until_first_empty_row(file_path)
    return df

def reformat_date(date_str: str) -> str:
    """
    Reformat a date string from 'YYYY-MM-DD hh:mm AM/PM' to 'YYYY-MM-DD hh:mm:ss'.
    Args:
    date_str (str): The date string to reformat.
    Returns:
    str: The reformatted date string.
    """
    # Original date format
    original_format = "%Y-%m-%d %I:%M %p"
    # Desired date format
    new_format = "%Y-%m-%d %H:%M:%S"
    
    # Parse the original date string into a datetime object
    datetime_obj = datetime.strptime(date_str, original_format)
    # Format the datetime object into the new format
    reformatted_date_str = datetime_obj.strftime(new_format)
    
    return reformatted_date_str

def check_dante(df,how_came_first):
    was_a_dante = []
    for i in range(df.shape[0]):
        date_part = df['Max Date'][i].strftime('%Y-%m-%d')
        # Combine date part with 'Max' and 'Min' times as strings
        max_str = f"{date_part} {df['Max'][i]}"
        min_str = f"{date_part} {df['Min'][i]}"
        max_date_str = df['Max Date'][i].strftime('%Y-%m-%d %I:%M %p')
        # Convert the combined strings back to datetime for comparison
        max_datetime = pd.to_datetime(max_str)
        min_datetime = pd.to_datetime(min_str)
        reformatted_max_date_str = reformat_date(max_date_str)
        # make a dection how to test min or max . 
        if how_came_first[i][0] == 'Min':
            #      Max Date         vs          min 
            if reformatted_max_date_str == (str(min_datetime)):
                # print("Max Date == to min, there is no dante")
                was_a_dante.append((how_came_first[i],False))
            else:
                was_a_dante.append((how_came_first[i],True))
                # print(f"there is a dante {str(min_datetime)} : {str(reformatted_max_date_str)}")

        elif how_came_first[i][0] == 'Max':
            #      Max Date         vs          max
            if reformatted_max_date_str == (str(max_datetime)):
                # print("Max == to max Date,there is no dante")
                was_a_dante.append((how_came_first[i],False))
            else:
                # print("there is a dante")
                was_a_dante.append((how_came_first[i],True))
    return was_a_dante

def get_trend_and_how_came_first(df):
    df_old = df
    print('df_old:',df_old)
    # print('df_old:',df_old.columns)
    # print('df_old:',df_old['Max Date'])
    # print('df_old:',df_old['Max'])
    # print('df_old:',df_old['Min'])
    
    list_of_how_came_first = []
    for i in range(df_old.shape[0]):
        date_part = df_old['Max Date'][i].strftime('%Y-%m-%d')
        # Combine date part with 'Max' and 'Min' times as strings
        max_str = f"{date_part} {df_old['Max'][i]}"
        min_str = f"{date_part} {df_old['Min'][i]}"
        max_date_str = df_old['Max Date'][i].strftime('%Y-%m-%d %I:%M %p')
        # Convert the combined strings back to datetime for comparison
        max_datetime = pd.to_datetime(max_str)
        min_datetime = pd.to_datetime(min_str)
       
        came_first = ""
        # Determine which time came first or if they are equal
        if max_datetime < min_datetime:
            came_first += f"Max"
        elif max_datetime > min_datetime:
            came_first += f"Min"
        else:
            came_first += f"Max and Min are equal"
        list_of_how_came_first.append((came_first,i)) # adding how came first into a list
        
    # print('list_of_how_came_first', list_of_how_came_first)
    ################### get trends up/down ##################################### 
    old_df_trends = []
    # Iterate over the given list and replace 'Min' with 'up_trend' and 'Max' with 'down_trend'
    for item, index in list_of_how_came_first:
        if item == 'Min':
            old_df_trends.append(('up_trend', index))
        elif item == 'Max':
            old_df_trends.append(('down_trend', index))
    #### get the trend (up or down) and how came first #######
    return old_df_trends,list_of_how_came_first 

def get_df(folder_name):
    #### get the df  - df_old #######
    # Specify the folder name and the file name
    file_name = f'{folder_name}_Batch_Control.xlsx'
    print(file_name)
    file_path = os.path.join(folder_name, file_name)
    df = read_until_first_empty_row(file_path)
    # print(df)
    return df

def find_all_false_to_true_indexes(old_list, new_list):
    indexes = []  # Initialize an empty list to store the indexes
    
    # Iterate over both lists simultaneously using enumerate and zip
    for i, (old_item, new_item) in enumerate(zip(old_list, new_list)):
        # Check if the old list has True and the new list has False at the same index
        if old_item[1] == True and new_item[1] == False:
            indexes.append(i)  # Append the index to the list

    return indexes 

def compare_dante_changes(old_list,new_list):
    # # Example usage REMOVE THIS IN PRODACTION 
    indexes = find_all_false_to_true_indexes(old_list, new_list)
    print(f"Indexes where old list is False and new list is True: {indexes}")
    return indexes

def comper_new_vs_old(was_a_dante_df_old,was_a_dante_df_new):
    # Comper new vs old. 
    indexes_places = compare_dante_changes(was_a_dante_df_old,was_a_dante_df_new)
    if (len(indexes_places) != 0):
        print("there is a flag of change.")
        print(f"{indexes_places}")
        return indexes_places
    else:
        print('no flag found yet')
    return 

def read_last_two_rows(file_path):
    """
    Reads the last two rows from a file if it exists.

    Parameters:
    file_path (str): The path to the file to read.

    Returns:
    list: A list containing the last two rows of the file, or an empty list if the file does not exist or has fewer than two rows.
    """
    if not os.path.isfile(file_path):
        print(f"The file {file_path} does not exist.")
        return []

    try:
        with open(file_path, 'r') as file:
            lines = file.readlines()
            if len(lines) < 2:
                print("The file has fewer than two rows.")
                return lines
            else:
                return lines[-2:]
    except Exception as e:
        print(f"An error occurred: {e}")
        return []

def compare_paths_by_timestamp(paths_list):
    """
    Compare paths in the list based on their timestamps.

    Parameters:
    - paths_list (list of str): List of file paths.

    Returns:
    - first_path_ordered (str): The first path in the order of timestamp.
    - second_path_ordered (str): The second path in the order of timestamp.
    """
    if len(paths_list) < 2:
        print("Error: Need at least two paths for comparison.")
        return None, None

    # Extract timestamps from each path
    timestamps = [extract_timestamp_from_path(path) for path in paths_list]

    # Find the index of the path with the earliest timestamp
    first_index = timestamps.index(min(timestamps))

    # Determine the second path index
    second_index = 1 - first_index

    # Return the paths in the order of their timestamps
    return paths_list[first_index], paths_list[second_index]

def extract_timestamp_from_path(file_path):
    """
    Extract timestamp from a file path.

    Parameters:
    - file_path (str): The file path.

    Returns:
    - timestamp (datetime.datetime): The extracted timestamp.
    """
    # Extract timestamp substring from file path
    timestamp_str = file_path.split("\\")[-2]  # Assuming the timestamp is in the second last part of the path
    
    # Convert timestamp string to datetime object
    timestamp = datetime.strptime(timestamp_str, "%Y%m%d_%H%M%S")
    return timestamp

def filter_trends_by_indices(flag_df_indices, new_df_trends):
    # Convert flag_df_indices to a set for faster lookup
    flag_df_indices_set = set(flag_df_indices)
    filtered_trends = [trend_tuple for trend_tuple in new_df_trends if trend_tuple[1] in flag_df_indices_set]
    
    return filtered_trends

def format_datetime_column(column_data):
    """Ensure datetime column is formatted consistently."""
    return column_data.dt.strftime('%Y-%m-%d %H:%M:%S.%f')

def process_trends_and_dante(df):
    df_trends, list_of_how_came_first = get_trend_and_how_came_first(df)
    # print('********************************************************')
    # print('list_of_how_came_first', list_of_how_came_first)
    # print('********************************************************')
    was_a_dante_df = check_dante(df, list_of_how_came_first)
    return df_trends, was_a_dante_df

def get_path_of_two_batch_files():

    # Example usage of reading the output 
    file_path = "tuple_output.txt"
    last_two_rows = read_last_two_rows(file_path)
    print(f'last_two_rows:',last_two_rows)
    print("first stage COMPLETE\n")
    print("")
    # new, we need to get the data  - 
    extracted_data = {}
    numbers_list = []
    paths_list = []
    for index, item in enumerate(last_two_rows):
        parts = item.split(',')
        date = parts[0].strip()
        path = parts[1].strip()
        numbers = parts[2].strip()
        # print(f'numbers {numbers}')
        numbers_list.append(numbers)
        extracted_data[index] = {
            "date": date,
            "path": path,
            "numbers": numbers
        }

        file_name = f"{numbers}_Batch_Control.xlsx"
        complete_path = path+"\\"+numbers+"\\"+file_name
        paths_list.append(complete_path)
    return compare_paths_by_timestamp(paths_list)

def append_to_file(df, df_new, new_df_trends, indexes_places, new_path, output_file='flags_output.csv'):
    if indexes_places:
        columns_to_keep = ['DT ', 'Tindex Duplicate  Point', 'Max Date','Sumbol']

        df['Max Date'] = pd.to_datetime(df['Max Date'])
        print(df.columns)
        
        flag_df = df_new.loc[indexes_places, columns_to_keep]
        flag_df['batch_folder'] = new_path
        flag_df['Max Date'] = pd.to_datetime(flag_df['Max Date'])

        # Check if the file already exists
        file_exists = os.path.isfile(output_file)
        
        indices_of_flag_df = flag_df.index.tolist()
        new_list_flag_trend = filter_trends_by_indices(indices_of_flag_df, new_df_trends)
        flag_df['Flag_Trend'] = new_list_flag_trend
       
        desired_order = ['Max Date', 'DT ', 'Tindex Duplicate  Point', 'Flag_Trend', 'batch_folder','Sumbol']
        print("columns:",desired_order)
        # Reorder the DataFrame
        df_reordered = flag_df[desired_order]
        print('df_reordered',df_reordered)
        
        df_reordered.to_csv(output_file, mode='a', header=not file_exists, index=False) # test 
        # print(pd.to_datetime(flag_df['Max Date']))

def get_paths_and_read_data():
    print("Stage 1: Starting to get paths and read data.")
    older_path, new_path = get_path_of_two_batch_files() 
    print(f"Stage 1: Retrieved paths - Older Path: {older_path}, New Path: {new_path}")
    
    df_old = read_until_first_empty_row(older_path)
    df_new = read_until_first_empty_row(new_path)
    print("Stage 1: Data has been read into DataFrames.")
    
    return df_old, df_new, new_path

def process_trends_and_dante_stage(df_old, df_new):
    print("Stage 2: Starting to process trends and Dante for old DataFrame.")
    old_df_trends, was_a_dante_df_old = process_trends_and_dante(df_old)
    print("Stage 2: Processed trends and Dante for old DataFrame.")
    
    print("Stage 2: Starting to process trends and Dante for new DataFrame.")
    new_df_trends, was_a_dante_df_new = process_trends_and_dante(df_new)
    print("Stage 2: Processed trends and Dante for new DataFrame.")
    
    print("Second stage COMPLETE !! \n")
    
    return old_df_trends, was_a_dante_df_old, new_df_trends, was_a_dante_df_new

def compare_and_append_to_file(df_old, df_new, new_df_trends, was_a_dante_df_old, was_a_dante_df_new, new_path):
    print("Stage 3: Starting comparison of new vs old DataFrames.")
    indexes_places = comper_new_vs_old(was_a_dante_df_old, was_a_dante_df_new)
    print("Stage 3: Comparison complete.")
    
    append_to_file(df_old, df_new, new_df_trends, indexes_places, new_path)
    print(indexes_places)
    if  indexes_places is not None:
        print("Stage 3: Done appending to file.")
        print("Stage 3: DataFrame slice has been appended to 'flags_output.csv'.")

    print("Third stage COMPLETE !!\n")

def main():
    # Stage 1: Get Paths and Read Data
    df_old, df_new, new_path = get_paths_and_read_data()
    print(f"{new_path}")
    
    # Stage 2: Process Trends and Dante
    old_df_trends, was_a_dante_df_old, new_df_trends, was_a_dante_df_new = process_trends_and_dante_stage(df_old, df_new)
    print("was_a_dante_df_new",was_a_dante_df_new)
    print("was_a_dante_df_old",was_a_dante_df_old)
    print(df_new)
    print(df_new['Max'])
    # Stage 3: Compare and Append to File
    compare_and_append_to_file(df_old, df_new, new_df_trends, was_a_dante_df_old, was_a_dante_df_new, new_path)

if __name__ == '__main__':
    main()
