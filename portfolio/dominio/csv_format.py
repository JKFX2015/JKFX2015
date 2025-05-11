# Ticket,OpenTime,CloseTime,Action,Size,Symbol,OpenPrice,ClosePrice,CommSwap,PL,Comment,MagicNumber

import json
import polars as pl


class CSVFormat:
    def __init__(self):
        self.Ticket =''
        self.OpenTime = ''
        self.CloseTime = ''
        self.Action = ''
        self.Size = 0.0
        self.Symbol = ''
        self.OpenPrice = 0.0   
        self.ClosePrice = 0.0
        self.CommSwap = 0.0
        self.PL = 0.0
        self.Comment = ''
        self.MagicNumber = ''    
    
    def to_dict(self):
        return {
            "Ticket": self.Ticket,
            "OpenTime": self.OpenTime,
            "CloseTime": self.CloseTime,
            "Action": self.Action,
            "Size": self.Size,
            "Symbol": self.Symbol,
            "OpenPrice": self.OpenPrice,
            "ClosePrice": self.ClosePrice,
            "CommSwap": self.CommSwap,
            "PL": self.PL,  
            "Comment": self.Comment,
            "MagicNumber": self.MagicNumber
        }
    
    
    
    def scheme_overrides(self):
        return {
            "Ticket":pl.Utf8,
            "OpenTime":pl.Utf8,
            "CloseTime":pl.Utf8,
            "Action":pl.Utf8,
            "Size":pl.Float64,
            "Symbol":pl.Utf8,
            "OpenPrice":pl.Float64,
            "ClosePrice":pl.Float64,
            "CommSwap":pl.Float64,
            "PL":pl.Float64,
            "Comment":pl.Utf8,
            "MagicNumber":pl.Utf8
        }   
