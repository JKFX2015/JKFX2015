import json
import polars as pl
import pandas as pd

def get_part_rule(rule):
    rule = rule.replace('(', '').replace(')', '')
    if ">=" in rule:
        rule_tmp = rule.split('>=')
        column, value, comparation =  rule_tmp[0], rule_tmp[1], '>='
    elif "<=" in rule:       
        rule_tmp = rule.split('<=')
        column, value, comparation =  rule_tmp[0], rule_tmp[1], '<='
    elif ">" in rule:
        rule_tmp = rule.split('>')
        column, value, comparation =  rule_tmp[0], rule_tmp[1], '>'
    elif "<" in rule:       
        rule_tmp = rule.split('<')
        column, value, comparation =  rule_tmp[0], rule_tmp[1], '<'
    elif "==" in rule:
        rule_tmp = rule.split('==')
        column, value, comparation =  rule_tmp[0], rule_tmp[1], '=='
    else:
        raise ValueError(f"Comparation not supported: {rule}")  
    column = column.strip()
    value = value.strip()   
    comparation = comparation.strip()
    return column, float(value), comparation


def get_min_periods(rules_to_test,_metadata):
    min_periods=[]
    for i in range(len(rules_to_test)):
       
        rules_individuals=rules_to_test[i].split('&')
        columns_to_test=[]
        comparation_list=[]
        value_list=[]
        
        for rule in rules_individuals:
            column, value, comparation = get_part_rule(rule)
            columns_to_test.append(column)
            comparation_list.append(comparation)
            
            value_list.append(value)
        
        for col,comparation,value in zip(columns_to_test,comparation_list,value_list):
            # print(col,comparation,value)

            if 'expression_polars' in _metadata[col]['receta_generacion']:

                min_periods.append(1)
            elif 'python_calculation' in _metadata[col]['receta_generacion']:

                if 'window' in _metadata[col]['receta_generacion']['kwargs']:   
                    period=_metadata[col]['receta_generacion']['kwargs']['window']
                    min_periods.append(period)
                if 'window1' in _metadata[col]['receta_generacion']['kwargs']:   
                    period=_metadata[col]['receta_generacion']['kwargs']['window1']
                    min_periods.append(period)
                if 'window2' in _metadata[col]['receta_generacion']['kwargs']:   
                    period=_metadata[col]['receta_generacion']['kwargs']['window2']
                    min_periods.append(period)
                if 'period' in _metadata[col]['receta_generacion']['kwargs']:
                    period=_metadata[col]['receta_generacion']['kwargs']['period']
                    min_periods.append(period)
     
    if len(min_periods)>0:
        return max(min_periods)
    else:
        return 1
# def multiline_eval(df,expr:list):
#     contexto = {"df": df, "pl": pl, "pd": pd}
#     for i in range(len(expr)):
#         if i!=len(expr)-1:
#         #   print(f"exec :  {expr[i]}")
#           exec(compile(expr[i], 'file', 'exec'), contexto)
#         else:
#         #   print(f"eval :  {expr[i]}")
#           result = eval(expr[i], contexto)
#           return result
      
# def get_setup_code(df,rules_to_test,_metadata):
#     setup_codes=[]
#     df = pl.from_pandas(df)
#     df.columns = ['Open', 'High', 'Low', 'Close', 'Volume', 'vol', 'spread']
    
#     # df = df['Date','Open','High','Low','Close','Volume']
#     df = df[['Open','High','Low','Close','Volume']]
#     for i in range(len(rules_to_test)):
#         # print(rules_to_test[i])
        
#         rules_individuals=rules_to_test[i].split('&')
#         # rules_individuals=rules_to_test[0].split('&')
#         columns_to_test=[]
#         comparation_list=[]
#         value_list=[]
        
#         for rule in rules_individuals:
#             column, value, comparation = get_part_rule(rule)
#             columns_to_test.append(column)
#             comparation_list.append(comparation)
            
#             value_list.append(value)
        
#         setup_code = []
#         flag_error_setup_code=False
        
#         for col,comparation,value in zip(columns_to_test,comparation_list,value_list):
#             # print(col,comparation,value)

#             if 'expression_polars' in _metadata[col]['receta_generacion']:
#                 python_code  = _metadata[col]['receta_generacion']['python_calculation']#.replace('dyn int: ', '').replace('[', '').replace(']', '').replace('col("', 'df["').replace('")', '"]')
             
#                 # import_code = ''
#             elif 'python_calculation' in _metadata[col]['receta_generacion']:
#                 python_code  = _metadata[col]['receta_generacion']['python_calculation']
#                 # import_code = _metadata[col]['receta_generacion']['import_required']
#             try:
#                 #Agrega el codigo con el que se dispara la regla.
#                 setup_code.append(f'df["{col}"][i] {comparation} {value}')
#                 if isinstance(python_code,list):
#                     #genera la columna con el indicador de la regla
#                     serie_indicator=pl.Series(multiline_eval(df,python_code))
#                 else:
#                     #genera la columna con el indicador de la regla
#                     if 'import_required' in _metadata[col]['receta_generacion']:
#                         import_code = _metadata[col]['receta_generacion']['import_required']
#                         exec(import_code)
#                     serie_indicator= pl.Series(eval(python_code))
#                 df=df.with_columns(
#                     serie_indicator.alias(f'{col}')
#                     )
#             except Exception as e:
#                 # st.error(f"Error al importar el código: {e}")
#                 print(f"Error al importar el código: {e}")
#                 flag_error_setup_code=True
#                 # print("")
            
#         if len(setup_code)>0:
#             setup_code=' and '.join(setup_code)
#         else:
#             setup_code='True'  
                
                
#             setup_code_txt = ' and '.join(setup_codes)
#         setup_codes.append(setup_code)
#     # print(min_periods)
#     setup_code_txt = ' or '.join(setup_codes)
#     if not flag_error_setup_code:
#         return df,setup_code_txt
#     else:
#         return df,''
def multiline_eval(df,texto):
    contexto = {"df": df,"pd":pd,"pl":pl}
    exec(texto, contexto)
    return contexto['result']

def get_setup_code(df,rules_to_test,_metadata):
    setup_codes=[]
    df = pl.from_pandas(df)
    df.columns = ['Open', 'High', 'Low', 'Close', 'Volume', 'vol', 'spread']
    # df = df['Date','Open','High','Low','Close','Volume']
    min_periods=[]
    for i in range(len(rules_to_test)):
        # print(rules_to_test[i])
        
        rules_individuals=rules_to_test[i].split('&')
        # rules_individuals=rules_to_test[0].split('&')
        columns_to_test=[]
        comparation_list=[]
        value_list=[]
        
        for rule in rules_individuals:
            column, value, comparation = get_part_rule(rule)
            columns_to_test.append(column)
            comparation_list.append(comparation)
            
            value_list.append(value)
        
        setup_code = []
        flag_error_setup_code=False
        for col,comparation,value in zip(columns_to_test,comparation_list,value_list):
            # print(col,comparation,value)

            if 'expression_polars' in _metadata[col]['receta_generacion']:
                python_code  = _metadata[col]['receta_generacion']['python_calculation']#.replace('dyn int: ', '').replace('[', '').replace(']', '').replace('col("', 'df["').replace('")', '"]')
                min_periods.append(1)
                import_code = ''
            elif 'python_calculation' in _metadata[col]['receta_generacion']:
                python_code  = _metadata[col]['receta_generacion']['python_calculation']
                # print(_metadata[col]['receta_generacion']['kwargs']['window'])
                if 'window' in _metadata[col]['receta_generacion']['kwargs']:   
                    period=_metadata[col]['receta_generacion']['kwargs']['window']
                    min_periods.append(period)
                if 'window1' in _metadata[col]['receta_generacion']['kwargs']:   
                    period=_metadata[col]['receta_generacion']['kwargs']['window1']
                    min_periods.append(period)
                if 'window2' in _metadata[col]['receta_generacion']['kwargs']:   
                    period=_metadata[col]['receta_generacion']['kwargs']['window2']
                    min_periods.append(period)
                if 'period' in _metadata[col]['receta_generacion']['kwargs']:
                    period=_metadata[col]['receta_generacion']['kwargs']['period']
                    min_periods.append(period)
                import_code = ''
            try:
                if len(python_code.split("\n"))==1:
                    exec(import_code)
                    # exec('from ta.volatility import AverageTrueRange')
                    serie_indicator= pl.Series(eval(python_code))
                else:
                    serie_indicator= pl.Series(multiline_eval(df,python_code))
                df=df.with_columns(
                    serie_indicator.alias(f'{col}')
                    )
                setup_code.append(f'df["{col}"][i] {comparation} {value}')
            except Exception as e:
                print(f"Error al importar el código: {e}")
                # st.error(f"Error al importar el código: ")
                flag_error_setup_code=True
                # print("")
            
        if len(setup_code)>0:
            setup_code=' and '.join(setup_code)
        else:
            setup_code='True'  
                
                
            # setup_code_txt = ' and '.join(setup_codes)
        setup_codes.append(setup_code)
    # print(min_periods)
    setup_code_txt = ' or '.join(setup_codes)
    if len(min_periods)>0 and not flag_error_setup_code:
        return df,setup_code_txt,max(min_periods)
    else:
        return df,'',1

def load_metadata(output_metadata_path):
    """
    Carga un archivo JSON de metadatos.
    
    Args:
        output_metadata_path (str): Ruta al archivo JSON de metadatos
        
    Returns:
        dict: Diccionario con los metadatos cargados
    """
    try:
        with open(output_metadata_path, 'r', encoding='utf-8') as file:
            metadata = json.load(file)
        return metadata
    except json.JSONDecodeError as e:
        print(f"Error al decodificar el archivo JSON: {e}")
        return None
    except FileNotFoundError:
        print(f"El archivo {output_metadata_path} no existe")
        return None
    except Exception as e:
        print(f"Error inesperado al cargar el archivo: {e}")
        return None