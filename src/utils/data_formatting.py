def structurize_data(data: list):
    formattedData = {}
    inn = data[data.index('ИНН') + 1]
    if len(inn) == 10:
        IP = False

    if IP == True:
        formattedData['ИНН'] = inn
        formattedData['ОГРН'] = data[6]
        formattedData['Наименование'] = data[0]
        formattedData['Статус'] = data[1]
        formattedData['Тип'] = data[2]
        formattedData['Адрес'] = data[8]
        formattedData['ОКВЭД'] = data[-1]
    else:
        formattedData['ИНН'] = inn
        formattedData['ОГРН'] = data[6]
        formattedData['Наименование'] = data[0]
        formattedData['Статус'] = data[2]
        formattedData['Тип'] = data[3]
        formattedData['Адрес'] = data[data.index('Дата образования') + 2:data.index('Дата образования') + 4]
        formattedData['ОКВЭД'] = data[-1]
    return formattedData