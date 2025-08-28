import csv 
import os
import pandas as pd
from datetime import datetime

from read_until_empty_row import read_until_first_empty_row
from datetime import datetime

# for sending email 
from email.message import EmailMessage
import smtplib
import ssl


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

# works for live 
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
        # print("min_datetime",min_datetime)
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
    print('df_old:',df_old.columns)
    print('df_old:',df_old['Max Date'])
    print('df_old:',df_old['Max'])
    print('df_old:',df_old['Min'])
    
    list_of_how_came_first = []
    old_df_trends = []
    
    for i in range(df_old.shape[0]):
        try:
            # Check for missing or invalid data
            if pd.isna(df_old['Max Date'][i]) or pd.isna(df_old['Max'][i]) or pd.isna(df_old['Min'][i]):
                raise ValueError(f"/n Missing data at row {i}: {df_old.iloc[i]}")

            df_old['Max Date'] = pd.to_datetime(df_old['Max Date'], format="%Y-%m-%d %H:%M:%S", errors='coerce')  
            # Format date and combine with Max and Min times
            date_part = df_old['Max Date'][i].strftime('%Y-%m-%d')
            max_str = f"{date_part} {df_old['Max'][i]}"
            min_str = f"{date_part} {df_old['Min'][i]}"

            # Convert to datetime
            max_datetime = pd.to_datetime(max_str, errors='coerce')
            min_datetime = pd.to_datetime(min_str, errors='coerce')

            # Check if datetime conversion failed
            if pd.isna(max_datetime) or pd.isna(min_datetime):
                raise ValueError(f"Invalid datetime at row {i}: max_str={max_str}, min_str={min_str}")

            # Determine which time came first
            if max_datetime < min_datetime:
                came_first = "Max"
            elif max_datetime > min_datetime:
                came_first = "Min"
            else:
                came_first = "Max and Min are equal"

            list_of_how_came_first.append((came_first, i))

            # Determine trend (up or down)
            if came_first == "Min":
                old_df_trends.append(("up_trend", i))
            elif came_first == "Max":
                old_df_trends.append(("down_trend", i))

        except Exception as e:
            print(f"Error processing row {i}: {e}")
            # Handle missing or invalid data gracefully
            list_of_how_came_first.append(("Invalid Data", i))
            old_df_trends.append(("Invalid Data", i))

    return old_df_trends, list_of_how_came_first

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
    # print(f"Indexes where old list is False and new list is True: {indexes}")
    return indexes

def comper_new_vs_old(was_a_dante_df_old,was_a_dante_df_new):
    # Comper new vs old. 
    indexes_places = compare_dante_changes(was_a_dante_df_old,was_a_dante_df_new)
    print('indexes_places', indexes_places)
    # print('was_a_dante_df_old',was_a_dante_df_old)
    # print('')
    # print('was_a_dante_df_new',was_a_dante_df_new)

    if (len(indexes_places) != 0):
        print("there is a flag of change.")
        return indexes_places
    else:
        print('')
        # print('no flag found yet')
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
    - first_path_ordered (str): The path with the earliest timestamp.
    - second_path_ordered (str): The path with the second earliest timestamp.
    """
    if len(paths_list) < 2:
        print("Error: Need at least two paths for comparison.")
        return None, None

    # Extract timestamps from each path
    try:
        timestamps_with_paths = [
            (path, extract_timestamp_from_path(path)) for path in paths_list
        ]
    except Exception as e:
        print(f"Error while extracting timestamps: {e}")
        return None, None

    # Sort the list by timestamps
    sorted_paths = sorted(timestamps_with_paths, key=lambda x: x[1])

    # Extract the first and second paths
    first_path_ordered = sorted_paths[0][0]
    second_path_ordered = sorted_paths[1][0]

    return first_path_ordered, second_path_ordered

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

# is this need to be saved ? as is this in use ? 
def format_datetime_column(column_data):
    """Ensure datetime column is formatted consistently."""
    return column_data.dt.strftime('%Y-%m-%d %H:%M:%S.%f')

def process_trends_and_dante(df):
    df_trends, list_of_how_came_first = get_trend_and_how_came_first(df)
    print('********************************************************')
    print('list_of_how_came_first', list_of_how_came_first)
    print('********************************************************')
    was_a_dante_df = check_dante(df, list_of_how_came_first)
    return df_trends, was_a_dante_df

def get_path_of_two_batch_files():

    # Example usage of reading the output 
    file_path = "tuple_output.txt"
    last_two_rows = read_last_two_rows(file_path)
    print(f'last_two_rows:',last_two_rows)
    # print("first stage COMPLETE\n")
    # print("")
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

def extract_trend_from_string(input_string):
    """
    Extracts the trend (first element) from a string representing a tuple.

    Parameters:
        input_string (str): A string representation of a tuple (e.g., "('up_trend', 35)").

    Returns:
        str: The trend string (e.g., 'up_trend' or 'down_trend').
    """
    try:
        # Remove parentheses and split by comma
        elements = input_string.strip("()").split(",")
        # Extract and clean the first element (trend)
        trend = elements[0].strip().strip("'").strip('"')
        return trend
    except (IndexError, AttributeError):
        print("Error: The input string is invalid.")
        return None

def extract_trend(value):
    """
    Extract the trend from the given value.
    If the value is a tuple, we will take the first element (assuming it's the relevant value).
    
    Args:
        value (str or tuple): The value to extract the trend from.
        
    Returns:
        str: The extracted trend.
    """
    if isinstance(value, tuple):
        value = value[0]  # Assuming the first element in the tuple is the string representing the trend.
    return value.strip() if isinstance(value, str) else value  # Ensure only string values are stripped.

def get_dt_by_tindex_list(df, tindex_values):
    """
    Filters the DataFrame for each value in 'tindex_values' and returns a dictionary
    where the key is the tindex value and the value is a list of tuples (index, DT, Trend).

    Args:
        df (pd.DataFrame): The input DataFrame.
        tindex_values (list): A list of values to filter in the 'Tindex Duplicate Point' column.

    Returns:
        dict: A dictionary with tindex values as keys and lists of (index, DT, Trend) tuples as values.
    """
    result = {}
    for tindex_value in tindex_values:
        # Ensure you're working on a copy of the filtered DataFrame
        filtered_df = df[df['Tindex Duplicate  Point'] == tindex_value].copy()
        
        # Safely apply the trend extraction logic
        filtered_df.loc[:, 'Trend'] = filtered_df['Flag_Trend'].apply(extract_trend)  # .loc to avoid warnings
        
        # Store the result as tuples (index, DT, Trend)
        result[tindex_value] = list(zip(filtered_df.index, filtered_df['DT '], filtered_df['Trend']))
        
    return result

def read_last_line(csv_file):
    """
    Reads the last line of a CSV file.

    Parameters:
        csv_file (str): The path to the CSV file.

    Returns:
        list: The last line of the CSV file as a list of values.
        None: If the file is empty or an error occurs.
    """
    try:
        with open(csv_file, 'r') as file:
            reader = csv.reader(file)
            last_line = None
            for row in reader:
                last_line = row  # Keep updating to the last row
        return last_line
    except Exception as e:
        print(f"An error occurred: {e}")
        return None

def get_bigger_list(list1, list2):
    # Compare the lengths of both lists and return the bigger one
    if len(list1) > len(list2):
        return list1
    else:
        return list2

def remove_rows_from_df(df, remove_indices):
    """
    Removes rows from the DataFrame based on the provided list of indices.
    
    :param df: The input DataFrame
    :param remove_indices: List of row indices to remove
    :return: A new DataFrame with the specified rows removed
    """
    # Use .drop() to remove rows by index, and return the resulting DataFrame
    return df.drop(index=remove_indices, errors='ignore')

def append_to_file(df, df_new, new_df_trends, indexes_places, new_path, output_file='flags_output.csv'):
       trend_last_row  = None
       if indexes_places:
        columns_to_keep = ['DT ', 'Tindex Duplicate  Point', 'Max Date' , 'Sumbol'] ### ADD Here the other file there is here Sumbol  new 
        df['Max Date'] = pd.to_datetime(df['Max Date'])
        flag_df = df_new.loc[indexes_places, columns_to_keep]
        flag_df['batch_folder'] = new_path
        flag_df['Max Date'] = pd.to_datetime(flag_df['Max Date'])

        # Check if the file already exists
        file_exists = os.path.isfile(output_file)
        indices_of_flag_df = flag_df.index.tolist()
        new_list_flag_trend = filter_trends_by_indices(indices_of_flag_df, new_df_trends)
        flag_df['Flag_Trend'] = new_list_flag_trend
        desired_order = ['Max Date', 'DT ', 'Tindex Duplicate  Point', 'Flag_Trend', 'batch_folder','Sumbol'] # sumbol here is new 
        ###### Need to add here the palce of whice data to sort not to go in the data ####### 
        df_reordered = flag_df[desired_order]
        # print('df_reordered')
        print(df_reordered,"\n")
        df_reordered.to_csv('flags_output.csv', mode='a', header=not file_exists, index=False) 
        # To Do :
        # if the file exits read the last line from the bottom line , if the trend of the last bottom line as the same trend as the group, write all of them . 
        # if the trend is not the same , dont add them to the flag file , 
        # Read the flags_output.csv last line . 
        last_line = read_last_line(csv_file ='flags_output.csv')
        if last_line:
            tindex_duplicate_point  = last_line[1]
            trend_last_row = extract_trend_from_string((last_line[3]))
            print("Last Line:", last_line)
            print('********************************************************')
            print('trend last row:',trend_last_row) 
            print('********************************************************')
            print('tindex_duplicate_point:',tindex_duplicate_point)  
            print('')
        else:
            print("The file is empty or could not be read.")
        # if the same trend , send to file , 
        # if not the same trend, remove and just send the rest to the file , 
        tindex_values = [1.75, 1.8, 1.85 ,1.9]
        Tindex_Duplicate_Point_results = get_dt_by_tindex_list(df_reordered, tindex_values)
        print(Tindex_Duplicate_Point_results,"\n")
        # Get the list of the Tindex duplicate point.
        for tindex_value, data_list in Tindex_Duplicate_Point_results.items():
            if len(data_list) < 9:
                print(f"Tindex Value: {tindex_value}, Length: {len(data_list)}, Data: {data_list}")
        print("")
        formatted_results = {}
        # Iterate through each key-value pair in the original dictionary
        for tindex_value, data_list in Tindex_Duplicate_Point_results.items():
            up_trend_data = []
            down_trend_data = []
            
            # Split the data into up_trend and down_trend
            for entry in data_list:
                index, value, trend = entry
                if trend == 'up_trend':
                    up_trend_data.append((index, value, trend))
                else:
                    down_trend_data.append((index, value, trend))
            
            # Store the separated data for each Tindex value
            formatted_results[tindex_value] = {
                'up_trend': up_trend_data,
                'down_trend': down_trend_data
            }
        # Get the UP / Down trend into list . for every Tindex Value: 1.75  example : Tindex Value: 1.75, Length: 6, Data: [(3, 0.0007, 'down_trend'), (4, 0.0006, 'down_trend'), (5, 0.0005, 'down_trend'), (6, 0.0004, 'down_trend'), (7, 0.0003, 'down_trend'), (8, 0.0002, 'up_trend')]
        index_to_remove = []
        # Output the formatted results
        for tindex_value, trend_data in formatted_results.items():
            print(f"Tindex Value: {tindex_value}")
            print(f"Up Trend Data: {trend_data['up_trend']}")
            print(f"Down Trend Data: {trend_data['down_trend']}")
            bigger_list = get_bigger_list(trend_data['up_trend'], trend_data['down_trend'])
            print('')
            print("bigger_list:", bigger_list)

            if not bigger_list:
                print("Error: bigger_list is empty.")
                bigger_list_trend = None  # Or set a default value
            else:
                # Safely access the desired element
                if len(bigger_list[0]) > 2:
                    bigger_list_trend = bigger_list[0][2]
                else:
                    print("Error: bigger_list[0] does not have enough elements.")
                    bigger_list_trend = None  # Handle this case appropriately




            # bigger_list_trend = bigger_list[0][2]
            # Compere trends, 
            if (bigger_list_trend == trend_last_row): # Same trend 
                print("they have the same trend ")
            elif not ( trend_last_row == bigger_list_trend ): # Not the same trend 
                print(f"They dont have the same trend , remove them from the df , flags_output.csv file {bigger_list_trend} ? {trend_last_row} ")
                for i in range(len(bigger_list)): # TO DO : remove all of the cases if it the length is bigger then 3 , 
                    # Remove from here the cases that are more then 4.
                    if (len(bigger_list)> 4):
                        index_to_remove.append((bigger_list[i][0])) # list of index_to_remove 
                        print('index_to_remove ', index_to_remove)
            
        print('index_to_remove ', index_to_remove)

        df_reordered = remove_rows_from_df(df_reordered, index_to_remove)
            # To Do if 
            # test what needs to get tested first,The len of 4 if it comes,
            # if len(bigger_list)>4:
            # print(bigger_list)      
        # print("formatted_results" ,formatted_results)

        ####### end of new feature 
        df_reordered.to_csv(output_file, mode='a', header=not file_exists, index=False) 

def get_paths_and_read_data():
    # print("Stage 1: Starting to get paths and read data.")
    older_path, new_path = get_path_of_two_batch_files() 
    # print(f"Stage 1: Retrieved paths - Older Path: {older_path}, New Path: {new_path}")
    
    df_old = read_until_first_empty_row(older_path)
    df_new = read_until_first_empty_row(new_path)
    # print("Stage 1: Data has been read into DataFrames.")
    
    return df_old, df_new, new_path

def process_trends_and_dante_stage(df_old, df_new):
    old_df_trends, was_a_dante_df_old = process_trends_and_dante(df_old)
    new_df_trends, was_a_dante_df_new = process_trends_and_dante(df_new)
    # print("Stage 2: Starting to process trends and Dante for old DataFrame.")
    # print("Stage 2: Processed trends and Dante for old DataFrame.")
    # print("Stage 2: Starting to process trends and Dante for new DataFrame.")
    # print("Stage 2: Processed trends and Dante for new DataFrame.")
    # print("Second stage COMPLETE !! \n")
    return old_df_trends, was_a_dante_df_old, new_df_trends, was_a_dante_df_new

def compare_and_append_to_file(df_old, df_new, new_df_trends, was_a_dante_df_old, was_a_dante_df_new, new_path):

    # Save the time of the first line of batch control for back tesing - TIME KEEPER
    df_new['Max Date'] = pd.to_datetime(df_new['Max Date'])
    print('df_new 532', df_new)
    first_time = df_new.iloc[0]['Max Date']
    print('first_time', first_time)
    df_first_time = pd.DataFrame([{"Max Date": first_time}])
    df_first_time.to_csv("first_time.csv", index=False)
    print("Saved to first_time.csv")






    indexes_places = comper_new_vs_old(was_a_dante_df_old, was_a_dante_df_new)
    # print("Stage 3: Starting comparison of new vs old DataFrames.")
    # print("Stage 3: Comparison complete.")
    
    append_to_file(df_old, df_new, new_df_trends, indexes_places, new_path)
    # print(indexes_places)
    if  indexes_places is not None:
        print("Stage 3: DataFrame slice has been appended to 'flags_output.csv'.")
    # print("Third stage COMPLETE !!\n")

def format_rapid_patterns(df):
    """
    Returns a formatted message string if there are at least 2 rapid rise/decline patterns.
    Otherwise, returns an empty string.
    """
    filtered = df[df['Pattern Type'].isin(['rapid rise', 'rapid decline'])][['DT ', 'Pattern Type']]
    
    if len(filtered) < 2:
        return ""

    message = "\n".join(
        f"{dt:<10} {', '.join(patterns)}"
        for dt, patterns in filtered.groupby('DT ')['Pattern Type'].apply(list).items()
    )
    return message



def send_email(subject, body, email_sender, email_password, email_receiver):
    # Create an EmailMessage object
    email_message = EmailMessage()
    email_message["From"] = email_sender
    email_message["To"] = email_receiver
    email_message["Subject"] = subject
    email_message.set_content(body)

    # Try to send the email
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context()) as smtp:
            smtp.login(email_sender, email_password)
            smtp.send_message(email_message)
        print("Email sent successfully!")
    except Exception as e:
        print(f"Error sending email: {str(e)}")


def main():
    # Stage 1: Get Paths and Read Data
    df_old, df_new, new_path = get_paths_and_read_data()



    
    print('')
    print('')
    print('')
    print('')

    # Stage 2: Process Trends and Dante
    old_df_trends, was_a_dante_df_old, new_df_trends, was_a_dante_df_new = process_trends_and_dante_stage(df_old, df_new)
    
    # Stage 3: Compare and Append to File
    compare_and_append_to_file(df_old, df_new, new_df_trends, was_a_dante_df_old, was_a_dante_df_new, new_path)
    

    # print(df_new['Pattern Type'])
    for i in range(len(df_new)):
        print(f"Row {i}: {df_new['Pattern Type'][i]}")


    # if there is rapid rise or rapid decline send email to the email_receivers user's .
    message = format_rapid_patterns(df_new)

    if message:
        subject = "DT's "
        body = f"Hi,\n {message}"
        email_sender = "gavriel@amiteam.net"
        email_password = "akmz mzqy okrc farh" # A token password ,Not you email password . 
        email_receivers = ["gavrielmn@gmail.com"]
        # email_receivers = ["gavrielmn@gmail.com", "yakov@amiteam.net", "pinchas@amiteam.net"]

        if message !='' :
            for receiver in email_receivers:
                send_email(subject, body, email_sender, email_password, receiver)
  
    # import openpyxl
    # from openpyxl import load_workbook, Workbook
    # from openpyxl.utils import get_column_letter
    # from datetime import datetime, timedelta
    # import os

    # # Collect pattern types dynamically from df_new
    # new_time_column_values = []
    # for i in range(len(df_new)):
    #     new_time_column_values.append(df_new['Pattern Type'][i])

    # def append_time_column(filename):
    #     # Ensure the folder exists
    #     folder_name = "pattern type"
    #     os.makedirs(folder_name, exist_ok=True)

    #     # Create full file path in the folder
    #     file_path = os.path.join(folder_name, filename)

    #     try:
    #         wb = load_workbook(file_path)
    #         sheet = wb.active
    #     except FileNotFoundError:
    #         wb = Workbook()
    #         sheet = wb.active

    #         # Create headers
    #         headers = ["DT"]
    #         current_time = datetime.now().replace(second=0, microsecond=0)
    #         headers.append(current_time.strftime("%H:%M:%S"))  # Start time header
    #         sheet.append(headers)

    #         # Initialize the rows with DT values
    #         dts = [0.002, 0.0009, 0.0008, 0.0007, 0.0006, 0.0005, 0.0004, 0.0003, 0.0002]
    #         for i, dt in enumerate(dts):
    #             value = new_time_column_values[i] if i < len(new_time_column_values) else ""
    #             sheet.append([dt, value])

    #         # Freeze
    #         sheet.freeze_panes = sheet['B2']

    #         # Auto-size columns
    #         for col in sheet.columns:
    #             max_length = 0
    #             col_letter = get_column_letter(col[0].column)
    #             for cell in col:
    #                 if cell.value:
    #                     max_length = max(max_length, len(str(cell.value)))
    #             sheet.column_dimensions[col_letter].width = max_length + 2

    #         wb.save(file_path)
    #         wb.close()
    #         return

    #     # Add new time column with current time as header
    #     current_time = datetime.now().replace(second=0, microsecond=0)
    #     new_time_str = current_time.strftime("%H:%M:%S")

    #     # Append time header in next available column
    #     last_col = sheet.max_column + 1
    #     sheet.cell(row=1, column=last_col, value=new_time_str)

    #     # Append values under the new header
    #     for row in range(2, sheet.max_row + 1):
    #         value = new_time_column_values[row - 2] if (row - 2) < len(new_time_column_values) else ""
    #         sheet.cell(row=row, column=last_col, value=value)

    #     # Freeze
    #     sheet.freeze_panes = sheet['B2']

    #     # Auto-size columns
    #     for col in sheet.columns:
    #         max_length = 0
    #         col_letter = get_column_letter(col[0].column)
    #         for cell in col:
    #             if cell.value:
    #                 max_length = max(max_length, len(str(cell.value)))
    #         sheet.column_dimensions[col_letter].width = max_length + 2

    #     wb.save(file_path)
    #     wb.close()

    # if __name__ == "__main__":
    #     date = datetime.now().strftime('%m_%d')
    #     append_time_column(f"time_pattern_{date}.xlsx")

    # Test 
    import openpyxl
    from openpyxl import load_workbook, Workbook
    from openpyxl.utils import get_column_letter
    from datetime import datetime, timedelta
    import os

    # Example values
    new_time_column_values = []
    for i in range(len(df_new)):
        new_time_column_values.append(df_new['Pattern Type'][i])

    def append_time_column():
        # Get current time for header and filename
        now = datetime.now()
        current_time_str = now.strftime("%H:%M:%S")
        date_str = now.strftime("%Y-%m-%d")

        # Define path
        folder_path = r"G:\My Drive\1\patterns type"
        filename = f"time_pattern_{date_str}.xlsx"
        file_path = os.path.join(folder_path, filename)

        os.makedirs(folder_path, exist_ok=True)

        try:
            wb = load_workbook(file_path)
            sheet = wb.active
        except FileNotFoundError:
            wb = Workbook()
            sheet = wb.active
            # initialize headers
            headers = ["DT", current_time_str]
            sheet.append(headers)

            # initialize some DT rows
            dts = [0.002, 0.0009, 0.0008, 0.0007, 0.0006, 0.0005, 0.0004, 0.0003, 0.0002]
            for dt in dts:
                sheet.append([dt] + [""])

        else:
            # Append new time column
            last_time_col = sheet.max_column
            sheet.cell(1, last_time_col + 1, current_time_str)
            for row in range(2, sheet.max_row + 1):
                sheet.cell(row, last_time_col + 1, new_time_column_values[row - 2])

        # Freeze panes
        sheet.freeze_panes = sheet['B2']

        # Auto-size columns
        for col in sheet.columns:
            max_length = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            sheet.column_dimensions[col_letter].width = max_length + 2

        # Save file to destination
        wb.save(file_path)
        wb.close()

    # Run
    if __name__ == "__main__":
        append_time_column()





if __name__ == '__main__':
    main()



