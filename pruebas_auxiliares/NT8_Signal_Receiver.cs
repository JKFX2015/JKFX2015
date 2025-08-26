// Este namespace es obligatorio, no lo cambies
namespace NinjaTrader.NinjaScript.Indicators
{
    using System;
    using System.Text;
    using System.IO;

    public class NT8SignalReceiver : Indicator
    {
        private bool isConnected = false;
        private string lastSignal = "";
        private string ordersFile = "C:\\temp\\nt8_orders.txt";
        private long lastFilePosition = 0;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = @"Indicador para recibir señales de Python y ejecutar órdenes";
                Name = "NT8SignalReceiver";
                Calculate = Calculate.OnBarClose;
                IsOverlay = false;
                DisplayInDataBox = true;
                DrawOnPricePanel = true;
                DrawHorizontalGridLines = true;
                DrawVerticalGridLines = true;
                PaintPriceMarkers = true;
                ScaleJustification = NinjaTrader.Gui.Chart.ScaleJustification.Right;
                IsSuspendedWhileInactive = true;
            }
            else if (State == State.Configure)
            {
                // Configuración adicional si es necesaria
            }
            else if (State == State.DataLoaded)
            {
                try
                {
                    // Verificar conectividad básica
                    isConnected = true;
                    Print("Indicador de señales iniciado exitosamente");
                    
                    // Crear archivo si no existe
                    if (!File.Exists(ordersFile))
                    {
                        File.WriteAllText(ordersFile, "");
                    }
                }
                catch (Exception ex)
                {
                    Print("Error inicializando indicador: " + ex.Message);
                    isConnected = false;
                }
            }
            else if (State == State.Terminated)
            {
                try
                {
                    isConnected = false;
                    Print("Indicador terminado");
                }
                catch (Exception ex)
                {
                    Print("Error al terminar indicador: " + ex.Message);
                }
            }
        }

        protected override void OnBarUpdate()
        {
            try
            {
                if (isConnected && CurrentBar > 0)
                {
                    // Leer señales de Python
                    ProcessSignalsFromPython();
                }
            }
            catch (Exception ex)
            {
                Print("Error en OnBarUpdate: " + ex.Message);
            }
        }

        private void ProcessSignalsFromPython()
        {
            try
            {
                if (!File.Exists(ordersFile))
                    return;

                using (FileStream fs = new FileStream(ordersFile, FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
                {
                    if (fs.Length <= lastFilePosition)
                        return;

                    fs.Seek(lastFilePosition, SeekOrigin.Begin);
                    using (StreamReader reader = new StreamReader(fs))
                    {
                        string line;
                        while ((line = reader.ReadLine()) != null)
                        {
                            if (!string.IsNullOrEmpty(line))
                            {
                                ProcessSignal(line);
                            }
                        }
                    }
                    lastFilePosition = fs.Length;
                }
            }
            catch (Exception ex)
            {
                Print("Error procesando señales: " + ex.Message);
            }
        }

        private void ProcessSignal(string signalJson)
        {
            try
            {
                // Parsear JSON manualmente
                var signal = ParseJsonSignal(signalJson);
                
                if (signal != null && signal["type"] == "SIGNAL")
                {
                    string action = signal["action"];
                    string symbol = signal["symbol"];
                    double price = Convert.ToDouble(signal["price"]);
                    double volume = Convert.ToDouble(signal["volume"]);
                    string reason = signal["reason"];

                    Print($"Señal recibida: {action} {symbol} @ {price} - {reason}");

                    // Ejecutar orden si el símbolo coincide
                    if (symbol == Instrument.FullName)
                    {
                        ExecuteOrder(action, volume, price, reason);
                    }
                }
            }
            catch (Exception ex)
            {
                Print("Error procesando señal: " + ex.Message);
            }
        }

        private System.Collections.Generic.Dictionary<string, string> ParseJsonSignal(string json)
        {
            try
            {
                var result = new System.Collections.Generic.Dictionary<string, string>();
                
                // Parsear JSON manualmente
                json = json.Trim();
                if (json.StartsWith("{") && json.EndsWith("}"))
                {
                    json = json.Substring(1, json.Length - 2);
                    string[] pairs = json.Split(',');
                    
                    foreach (string pair in pairs)
                    {
                        string[] keyValue = pair.Split(':');
                        if (keyValue.Length == 2)
                        {
                            string key = keyValue[0].Trim().Trim('"');
                            string value = keyValue[1].Trim().Trim('"');
                            result[key] = value;
                        }
                    }
                }
                
                return result;
            }
            catch (Exception ex)
            {
                Print("Error parseando JSON: " + ex.Message);
                return null;
            }
        }

        private void ExecuteOrder(string action, double volume, double price, string reason)
        {
            try
            {
                // Aquí implementarías la lógica de ejecución de órdenes
                // Por ahora solo imprimimos la información
                
                Print($"=== EJECUTANDO ORDEN ===");
                Print($"Acción: {action}");
                Print($"Símbolo: {Instrument.FullName}");
                Print($"Volumen: {volume}");
                Print($"Precio: {price}");
                Print($"Razón: {reason}");
                Print($"Hora: {Time[0]}");
                Print($"=========================");

                // Ejemplo de cómo ejecutar una orden real:
                // if (action == "BUY")
                // {
                //     EnterLong(volume, "Python Signal");
                // }
                // else if (action == "SELL")
                // {
                //     EnterShort(volume, "Python Signal");
                // }
            }
            catch (Exception ex)
            {
                Print("Error ejecutando orden: " + ex.Message);
            }
        }
    }
}

#region NinjaScript generated code. Neither change nor remove.

namespace NinjaTrader.NinjaScript.Indicators
{
	public partial class Indicator : NinjaTrader.Gui.NinjaScript.IndicatorRenderBase
	{
		private NT8SignalReceiver[] cacheNT8SignalReceiver;
		public NT8SignalReceiver NT8SignalReceiver()
		{
			return NT8SignalReceiver(Input);
		}

		public NT8SignalReceiver NT8SignalReceiver(ISeries<double> input)
		{
			if (cacheNT8SignalReceiver != null)
				for (int idx = 0; idx < cacheNT8SignalReceiver.Length; idx++)
					if (cacheNT8SignalReceiver[idx] != null &&  cacheNT8SignalReceiver[idx].EqualsInput(input))
						return cacheNT8SignalReceiver[idx];
			return CacheIndicator<NT8SignalReceiver>(new NT8SignalReceiver(), input, ref cacheNT8SignalReceiver);
		}
	}
}

namespace NinjaTrader.NinjaScript.MarketAnalyzerColumns
{
	public partial class MarketAnalyzerColumn : MarketAnalyzerColumnBase
	{
		public Indicators.NT8SignalReceiver NT8SignalReceiver()
		{
			return indicator.NT8SignalReceiver(Input);
		}

		public Indicators.NT8SignalReceiver NT8SignalReceiver(ISeries<double> input )
		{
			return indicator.NT8SignalReceiver(input);
		}
	}
}

namespace NinjaTrader.NinjaScript.Strategies
{
	public partial class Strategy : NinjaTrader.Gui.NinjaScript.StrategyRenderBase
	{
		public Indicators.NT8SignalReceiver NT8SignalReceiver()
		{
			return indicator.NT8SignalReceiver(Input);
		}

		public Indicators.NT8SignalReceiver NT8SignalReceiver(ISeries<double> input )
		{
			return indicator.NT8SignalReceiver(input);
		}
	}
}

#endregion
