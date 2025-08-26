#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Input;
using System.Windows.Media;
using System.Xml.Serialization;
using NinjaTrader.Cbi;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.Gui.SuperDom;
using NinjaTrader.Gui.Tools;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
using NinjaTrader.Gui.Tools;
#endregion

using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.AddOns;
using NinjaTrader.Data;
using System.Net;
using System.Text;
using System.IO;

namespace NinjaTrader.NinjaScript.AddOns
{
    public class SendMarketDataToApi : AddOnBase
    {
        private static string apiUrl = "http://localhost:5000/marketdata";  // Cambia esto a tu API

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "SendMarketDataToApi";
            }
            else if (State == State.Realtime)
            {
                // Versión simplificada sin referencias problemáticas
                Print("SendMarketDataToApi AddOn iniciado - versión simplificada");
            }
        }

        // Método simplificado que no usa MarketDataEventArgs
        public void SendDataToApi(string symbol, double price, long volume)
        {
            try
            {
                var json = $"{{\"instrument\":\"{symbol}\", \"price\":{price}, \"volume\":{volume}}}";
                PostJson(apiUrl, json);
            }
            catch (System.Exception ex)
            {
                Print("Error al enviar datos a la API: " + ex.Message);
            }
        }

        private void PostJson(string url, string json)
        {
            try
            {
                var request = WebRequest.Create(url);
                request.Method = "POST";
                byte[] byteArray = Encoding.UTF8.GetBytes(json);
                request.ContentType = "application/json";
                request.ContentLength = byteArray.Length;

                using (var dataStream = request.GetRequestStream())
                {
                    dataStream.Write(byteArray, 0, byteArray.Length);
                }

                using (var response = request.GetResponse())
                {
                    // Leer la respuesta si es necesario
                }
            }
            catch (System.Exception ex)
            {
                Print("Error al enviar datos a la API: " + ex.Message);
            }
        }
    }
}
