import pandas as pd 
import sys
import os

# Adding one folder back to the system path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import from helpers
from helpers import excel_io
# Import from read_until_empty_row in the parent folder
from read_until_empty_row import read_until_first_empty_row

from find_flag import check_dante

# Add the parent directory to the system path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'percentage')))

# Import the send_email function
from send_email import send_email


def get_file_path(filename):
    """
    Returns the full path to a file located in the 'C:\\projects\\AMI WE WORK HERE\\' directory.

    Args:
    - filename (str): The name of the file (e.g., 'flag.xlsx').

    Returns:
    - str: The absolute path to the file.
    """
    # Define the root path where the file is located
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    file_path = os.path.join(root_dir, filename)
    return file_path

def check_uniform_trend(dict_a):
    # Extract the trend values from the dictionary
    trend_values = set(dict_a.values())
    
    # Check if all trend values are the same
    if len(trend_values) == 1:
        return True, trend_values.pop()
    else:
        return False, None

def check_trend_consistency_in_dt(df):
    dt_list = [0.0002,0.0003,0.0004,0.0005,0.0006,0.0007,0.0008,0.0009]
    dt_trend = {
    0.0002: None,
    0.0003: None,
    0.0004: None,
    0.0005: None,
    0.0006: None,
    0.0007: None,
    0.0008: None,
    0.0009: None
    }

    # check if they have the same trend 
    print('df.shape[0]', df.shape[0])
    # for i in range(df.shape[0]): # original 
    for i in range(df.shape[0] - 1, -1, -1): # new way  #########################@@@@@@@@@@@@@@@@@@@@@@@@########
        dt = float(df['DT '][i])
        if dt in dt_list:
            print("It is in the list")
            # print('dt:', dt) # key 
            # print(df['Flag_Trend'][i]) # value
            # Add the values in the dict, Dict of all of the trends 
            dt_trend[dt] = df['Flag_Trend'][i]
            print(dt_trend , i+2)
            uniform, trend = check_uniform_trend(dt_trend)
            if uniform:
                print(f"All keys have the same trend ")
                return df['batch_folder'][i] , i+2 ,True
            else:
                pass
        else:
            print(f"It is not in the list")
    print('')
    print(dt_trend)
    return None, None , False

def get_trend_and_how_came_first(df):
    df_old = df
    
    list_of_how_came_first = []
    # for i in range(df_old.shape[0]): # old way 
    for i in range(df_old.shape[0] - 1, -1, -1):  # Change here , new way  #########################@@@@@@@@@@@@@@@@@@@@@@@@########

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

# original 
# def check_trends_in_range(df_trends, start, end):
#     trends_in_range = [df_trends[i][0] for i in range(start, end+1)]
    
#     # Check if all trends are the same
#     if all(trend == trends_in_range[0] for trend in trends_in_range):
#         return True, trends_in_range[0]  # All trends are the same
#     else:
#         return False, None

# new # @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@###@##2####2##@@#@#@##@####@#@#@#@#@#@#2#2#2#@##@#@##
def check_trends_in_range(df_trends, start, end):
    # Ensure indices are within bounds
    if start < 0 or end >= len(df_trends):
        raise IndexError("Start or end index is out of bounds.")

    # Get the trends at the start and end indices
    trend_start = df_trends[-start-1][0]  # Get the trend type at start index
    trend_end = df_trends[-end-1][0]      # Get the trend type at end index

    # Print the comparison and length of df_trends
    print(f'{trend_start} == {trend_end}')
    print("len of df trends ", len(df_trends))

    # Check if the trends at start and end are the same
    if trend_start == trend_end:
        return True, trend_start  # Start and end trends are the same
    else:
        return False, (trend_start, trend_end)  # Return both trends for clarity

def flag_trend_processing():
    email_text = sys.argv[1]
    email_names = email_text.split(", ")
    file_path = get_file_path('flag.xlsx')
    print("working on the file with path:", file_path)
    df = excel_io.read_the_batch_history_file(file_path)
    file_path, line_number, all_dt_in_same_trend = check_trend_consistency_in_dt(df)
    time_line = None  # Initialize time_line in case line_number is None
    if line_number is not None:
        try:
            time_line = df['Max Date'][line_number]
        except KeyError:
            print(f"Error: No such line_number {line_number} in 'Max Date' column")
    else:
        print("line_number is None, skipping this step and continuing.")
    print('file_path:', file_path)
    print('line_number at the flags:', line_number)
    print('all_dt_in_same_trend:', all_dt_in_same_trend)
    return all_dt_in_same_trend, file_path, email_names, time_line


def process_and_check_trends(file_path, email_names, all_dt_in_same_trend, time_line ):
    # Key Points:
    # The function reads the file if all_dt_in_same_trend is True.
    # It checks trends over defined ranges using check_trends_in_range.
    # If all trends in the range are consistent, it sends an email to each address in email_names.

    # Read the file if trends are consistent
    if all_dt_in_same_trend:
        df = read_until_first_empty_row(file_path)
        Sumbol = df['Sumbol'][0]
        df_trends, list_of_how_came_first = get_trend_and_how_came_first(df)

        ranges = [(1, 8), (10, 17), (19, 26), (28, 35)]
        # ranges = [(1,8)]
        
        # Loop over the defined ranges and check trends
        for start , end  in ranges:
            print('********************************************************')
            print('df_trends', df_trends)            
            print('start', start)            
            print('end', end)            

            is_same_trend_in_ranges, trend = check_trends_in_range(df_trends, start, end)
            print('is_same_trend_in_ranges :', is_same_trend_in_ranges)
            print('trend 198:', trend)
            print('********************************************************')

            if is_same_trend_in_ranges and all_dt_in_same_trend:
                ### need to add the symbol here #### 
                print(f"The numbers at index {start} to {end} are the same and the trend is '{trend}' {Sumbol}.")
                
                # Send message that all trends are consistent
                subject = f"All trends are the same  in {Sumbol}"
                body = (
                    f"\n All of the DT have the same trends at the Flag file, {trend} ,at the {Sumbol} from 0.0002 - 0.0009."
                    f" \n\n {trend}  - {Sumbol}  at time: {time_line}."
                )
                
                for email_address in email_names:
                    print('Email was sent to:', email_address)
                    email_sender = "gavriel@amiteam.net"
                    email_password = "akmz mzqy okrc farh"  # Token password, not the actual email password.
                    email_receiver = email_address
                    send_email(subject, body, email_sender, email_password, email_receiver)
                break
            else:
                print(f"The numbers at index {start} to {end} have different trends.")

def main():
    
    all_dt_in_same_trend, file_path, email_names , time_line = flag_trend_processing()
    process_and_check_trends(file_path, email_names, all_dt_in_same_trend ,time_line)
    
if __name__ == "__main__":
    main()
