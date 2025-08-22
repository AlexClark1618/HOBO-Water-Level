import csv
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import matplotlib.dates as mdates

#Note (11/8/24): Skipping data until 11/3/24 12:00:00 because of strange spike and decline in water level

date_time_col = []
water_level_col = []

with open("Oxy Borehole 2024-11-15 09_04_25 PST (Data PST).xlsx - Data.csv", 'r') as HOBO_data:

    csv_data = csv.reader(HOBO_data)
    
    next(csv_data)

    for row in csv_data:
        
        if abs(float(row[5]))<30:
            date_time_col.append(row[1])
            water_level_col.append(row[5])

index = date_time_col.index('11/11/2024 12:00:00')
#Shifting data based on index above
date_time_col = date_time_col[index:]
water_level_col = water_level_col[index:]

datetime_values = [datetime.strptime(ts, '%m/%d/%Y %H:%M:%S') for ts in date_time_col]
water_level_col = [float(val) for val in water_level_col]


#Shifting data to start at 30 minute interval
"""datetime_values = datetime_values[14:] #Not really needed
water_level_col = water_level_col[14:]"""

#print(water_level_col)

def running_average(data: list, r: "window radius"):

    running_avg_list = []

    for i in range(len(data)):

        list_window = data[-r+i: r+i+1]
        
        if not list_window or (r+i+1) > len(data): #Addresses the indexing errors at the boundaries #Note: Returning empty list becasue negative indices just reverse the order. So i can alter the code to do the except when the list is empty

            start_index = max(0, i - r)

            end_index = min(len(data), i + r + 1)    
                
            list_window = data[start_index: end_index]
            
            while len(list_window) < (2 * r + 1):
                    
                list_window += list_window #Duplicates list

        list_window_avg = sum(list_window) / len(list_window)

        running_avg_list.append(list_window_avg)

    return running_avg_list

ra_water_level_col = running_average(water_level_col, r = 1440)


#rate_of_change = np.diff(ra_water_level_col)
#print(np.mean(rate_of_change))
#print(f' running avg= {water_level_col}')

#For getting the values every thirty minutes
plt.figure(figsize=(10, 5))
plt.plot(datetime_values, water_level_col, label='Raw Data')
plt.plot(datetime_values, ra_water_level_col, label='Running Average')
"""specific_times = [dt for dt in datetime_values if dt.hour == 12]
specific_labels = [dt.strftime('%m/%d %I:%M:%S %p') for dt in specific_times]
plt.xticks(specific_times, specific_labels, rotation=0, fontsize=4)"""

plt.gca().xaxis.set_major_locator(mdates.HourLocator(byhour=[0]))  # Tick only at 12 AM and 12 PM
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%m/%d %I:%M:%S %p'))
plt.xticks(fontsize =6)

x = np.array([(date - datetime_values[0]).days for date in datetime_values])
y = np.array(ra_water_level_col)

slope, intercept = np.polyfit(x, y, 1)

best_fit_line = slope * x + intercept
print(f"Slope: {slope}")

#best_fit_dates = [datetime_values[0] + datetime.timedelta(days=n) for n in x]

plt.legend()
plt.show()

