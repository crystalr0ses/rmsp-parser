import os
import pandas as pd
from openpyxl import load_workbook
from src.utils.config_manager import load_config

def save_results(df:pd.DataFrame):
    cfg = load_config()
    PATH_TO_SAVE_LOC = cfg.get("path_to_save_loc", "")
    FILE_PATH = PATH_TO_SAVE_LOC + r'/result.xlsx'

    if not os.path.exists(FILE_PATH):
        df.to_excel(FILE_PATH, index=False)
    else:
        wb = load_workbook(FILE_PATH)
        ws = wb.active
        if ws:
            start_row = ws.max_row

        with pd.ExcelWriter(FILE_PATH, engine='openpyxl', mode='a', if_sheet_exists='overlay') as writer:
            df.to_excel(writer, index=False, startrow=start_row, header=False)
    
    # con = sqlite3.connect(r'C:\Users\Амир\entrepreneurs.db')
    # df.to_sql('clients 2025', con, index=False, if_exists='append')
    # con.close()
            
