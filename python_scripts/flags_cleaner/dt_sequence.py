import json
from datetime import datetime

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
    for i in range(df.shape[0] - 1, -1, -1): 
        dt = float(df['DT '][i])
        if dt in dt_list:
            print("It is in the list")
            # print('dt:', dt) # key 
            # print(df['Flag_Trend'][i]) # value
            # Add the values in the dict, Dict of all of the trends 
            dt_trend[dt] = df['Flag_Trend'][i]
            print(dt_trend , i+2)
            uniform, trend = check_uniform_trend(dt_trend)
            # print('send trend as :', trend)

            if uniform:
                print(f"All keys have the same trend ")
                email_trend = dt_trend[0.0002]
                print("email_trend:", email_trend)
                return df['batch_folder'][i] , i+2 ,True ,email_trend
            else:
                pass
        else:
            print(f"It is not in the list")
    print('')
    print(dt_trend)
    # dt_trend[0.0002]  WE need to send this in the email .
    email_trend = dt_trend[0.0002]
    return None, None , False , email_trend

def get_trend_and_how_came_first(df):
    df_old = df
    
    list_of_how_came_first = []
    # for i in range(df_old.shape[0]): # old way 
    for i in range(df_old.shape[0] - 1, -1, -1): 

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

def check_trends_in_range(df_trends, start, end):
    # Ensure indices are within bounds
    if start < 0 or end >= len(df_trends):
        raise IndexError("Start or end index is out of bounds.")

    # Get the trends at the start and end indices
    trend_start = df_trends[-start-1][0]  # Get the trend type at start index
    trend_end = df_trends[-end-1][0]      # Get the trend type at end index

    print(f'{trend_start} == {trend_end}')
    # Check if the trends at start and end are the same
    if trend_start == trend_end:
        return True, trend_start  # Start and end trends are the same
    else:
        return False,(trend_start, trend_end)  # Return both trends for clarity , need to make a decstion how is the right trend to give back here . 

def flag_trend_processing():
    email_text = sys.argv[1]
    email_names = email_text.split(", ")
    file_path = get_file_path('flag.xlsx')
    print("working on the file with path:", file_path)
    df = excel_io.read_the_batch_history_file(file_path)
    file_path, line_number, all_dt_in_same_trend, email_trend  = check_trend_consistency_in_dt(df)
    time_line = None  # Initialize time_line in case line_number is None
    if line_number is not None:
        try:
            time_line = df['Max Date'][line_number]
        except KeyError:
            print(f"Error: No such line_number {line_number} in 'Max Date' column")
    else:
        print("line_number is None, skipping this step and continuing.")
    print('file_path:', file_path)
    print('line_number at the flags:', line_number) # Line Number 
    print('all_dt_in_same_trend:', all_dt_in_same_trend)
    return all_dt_in_same_trend, file_path, email_names, time_line , email_trend

 ########################## new test ######################################################################

# Function to write content to a JSON file
def write_to_json(file_path, data):
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=4)

def read_email_state(file_path):
    try:
        with open(file_path, 'r') as file:
            data = json.load(file)
            return data
    except FileNotFoundError:
        print(f"The file {file_path} was not found.")
        return None
    except json.JSONDecodeError:
        print(f"Error decoding JSON from the file {file_path}.")
        return None

def compare_email_state(email_state, data):
    # Handle None cases
    if email_state is None or data is None:
        return True  # Consider it a difference if one of the dicts is None

    # Check if both 'last_trend' and 'last_sent_time' keys exist in both dictionaries
    if 'last_trend' not in email_state or 'last_trend' not in data:
        return True  # Missing key, so assume there's a difference
    if 'last_sent_time' not in email_state or 'last_sent_time' not in data:
        return True  # Missing key, assume a difference

    # Compare 'last_trend' values
    if email_state['last_trend'] != data['last_trend']:
        return True  # There's a difference in trends

    # Compare 'last_sent_time' values, with lenient parsing for small differences
    try:
        # Convert both times to datetime for accurate comparison
        email_time = datetime.strptime(email_state['last_sent_time'], '%Y-%m-%d %H:%M:%S.%f')
        data_time = datetime.strptime(data['last_sent_time'], '%Y-%m-%d %H:%M:%S.%f')

        # Check for differences within seconds, accounting for very small differences in time precision
        if abs((email_time - data_time).total_seconds()) > 0.001:
            return True  # There's a difference in times (larger than a millisecond)
    except ValueError:
        return True  # If there's an issue parsing the time, assume there's a difference

    # If both 'last_trend' and 'last_sent_time' are the same
    return False

def trend_direction(trend_symbol):
    if trend_symbol == '↗':
        return 'up_trend'
    elif trend_symbol == '↘':
        return 'down_trend'
    else:
        return 'invalid_trend'

def append_to_excel(time_line, currency_pair, trend_symbol, file_name='cusom_data.xlsx'):
    # Set the end time to the current datetime
    end_time = datetime.now()

    # Create a new row with the provided data
    new_row = {
        'Start': time_line,      # Start time (passed as time_line)
        'End': end_time,         # End time (current time)
        'Symbol': currency_pair, # Currency pair (Sumbol)
        'Trend': trend_symbol    # Trend symbol (up_trend or other)
    }

    # Check if the file exists
    if os.path.exists(file_name):
        # Load existing Excel file
        df = pd.read_excel(file_name)
        # Append the new row to the DataFrame
        df = df._append(new_row, ignore_index=True)
    else:
        # Create a new DataFrame with the new row
        df = pd.DataFrame([new_row])

    # Write the updated DataFrame back to the Excel file
    df.to_excel(file_name, index=False)

# new way test ,send only one email . 
def process_and_check_trends(file_path, email_names, all_dt_in_same_trend, time_line , email_trend):
    # Key Points:
    # The function reads the file if all_dt_in_same_trend is True.
    # It checks trends over defined ranges using check_trends_in_range.
    # If all trends in the range are consistent, it sends an email to each address in email_names.


    # Read the file if trends are consistent
    if all_dt_in_same_trend:
        print('file_path', file_path)
        df = read_until_first_empty_row(file_path)
        Sumbol = df['Sumbol'][0]
        df_trends, list_of_how_came_first = get_trend_and_how_came_first(df)
        ranges = [(1, 8), (10, 17), (19, 26), (28, 35)]

        # Path to the JSON file
        state_file = 'email_state.json'
        script_dir = os.path.dirname(os.path.abspath(__file__))
        state_file = os.path.join(script_dir, 'email_state.json')
        print("state_file:", state_file)

        # Read the JSON content for comparison
        email_state = read_email_state(state_file)
        print("email_state:", email_state)

        trend_symbol = trend_direction(email_trend)
        print('trend_symbol', trend_symbol)

        # Loop over the defined ranges and check trends
        for start, end in ranges:
            print("Checking trends for range:", start, "to", end)
            is_same_trend_in_ranges, trend = check_trends_in_range(df_trends, start, end)
            print('Is same trend in range:', is_same_trend_in_ranges)

            # Prepare data to store in JSON file
            # "last_trend": trend,
            data = {
                "last_trend": trend_symbol,
                "last_sent_time": str(time_line)  # Converting datetime to a string
            }
            print("Prepared data:", data)

            # Check if there's a change in trend or time
            trend_and_time_diff = compare_email_state(email_state, data)
            print("Trend and time difference:", trend_and_time_diff)

            # If trends are the same across all ranges, check if we need to send the email
            if trend_and_time_diff:
                if is_same_trend_in_ranges and all_dt_in_same_trend:
                    print(f"The numbers at index {start} to {end} are the same and the trend is '{trend_symbol}' {Sumbol}.")
                    
                    # Send email notification about consistent trends
                    subject = f"All trends are the same in {Sumbol}"
                    body = (
                        f"\n All of the DT have the same trends at the Flag file, {trend_symbol}, at the {Sumbol} "
                        f"from 0.0002 - 0.0009."
                        f"\n\n {email_trend} - {Sumbol} ."
                        f"\n\n start: {time_line}                 time of the start of the count"
                        f"\n\n end: {datetime.now()}              time of the end of the count"
                    )
                    start = time_line
                    end = datetime.now() # not in the input , in the function itself.
                    trend_symbol #  'up_trend'
                    currency_pair = Sumbol

                    append_to_excel(start, currency_pair, trend_symbol, file_name='custom_data.xlsx')



                    for email_address in email_names:
                        print(f'Email sent to: {email_address}')
                        email_sender = "gavriel@amiteam.net"
                        email_password = "akmz mzqy okrc farh"  # Use your actual email token here
                        send_email(subject, body, email_sender, email_password, email_address)

                    # After sending the email, update the state file with the new trend and time
                    write_to_json(state_file, data)
                    print(f"Data written to {state_file} successfully.")
                    break  # Break out of the loop after sending the email
                else:
                    print(f"The numbers at index {start} to {end} have different trends.")
            print("End of check for range", start, "to", end)

def main():
    all_dt_in_same_trend, file_path, email_names , time_line, email_trend = flag_trend_processing() # get from here the email trend  
    print('file_path of the live:', file_path)
    process_and_check_trends(file_path, email_names, all_dt_in_same_trend ,time_line ,email_trend)
    
if __name__ == "__main__":
    main()
