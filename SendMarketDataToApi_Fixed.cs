// Versión FINAL CORREGIDA - Sin dependencias problemáticas
namespace NinjaTrader.NinjaScript.Indicators
{
    using System;
    using System.Text;
    using System.IO;

    public class SendMarketDataToApi : Indicator
    {
        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "Indicador para enviar datos de mercado a API";
                Name = "SendMarketDataToApi";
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
        }

        protected override void OnBarUpdate()
        {
            if (CurrentBar > 0)
            {
                try
                {
                    string fileName = "C:\\temp\\nt8_market_data.txt";
                    if (!Directory.Exists("C:\\temp"))
                        Directory.CreateDirectory("C:\\temp");

                    // Crear datos estructurados SIN timeframe problemático
                    string data = string.Format(
                        "{{\"symbol\":\"{0}\",\"datetime\":\"{1}\",\"open\":{2},\"high\":{3},\"low\":{4},\"close\":{5},\"volume\":{6}}}",
                        Instrument.FullName,
                        Time[0].ToString("yyyy-MM-dd HH:mm:ss"),
                        Open[0].ToString("F2"),
                        High[0].ToString("F2"),
                        Low[0].ToString("F2"),
                        Close[0].ToString("F2"),
                        Volume[0]
                    );
                    
                    File.AppendAllText(fileName, data + Environment.NewLine);
                }
                catch (Exception ex)
                {
                    Print("Error SendMarketDataToApi: " + ex.Message);
                }
            }
        }
    }
}

#region NinjaScript generated code. Neither change nor remove.

namespace NinjaTrader.NinjaScript.Indicators
{
	public partial class Indicator : NinjaTrader.Gui.NinjaScript.IndicatorRenderBase
	{
		private SendMarketDataToApi[] cacheSendMarketDataToApi;
		public SendMarketDataToApi SendMarketDataToApi()
		{
			return SendMarketDataToApi(Input);
		}

		public SendMarketDataToApi SendMarketDataToApi(ISeries<double> input)
		{
			if (cacheSendMarketDataToApi != null)
				for (int idx = 0; idx < cacheSendMarketDataToApi.Length; idx++)
					if (cacheSendMarketDataToApi[idx] != null &&  cacheSendMarketDataToApi[idx].EqualsInput(input))
						return cacheSendMarketDataToApi[idx];
			return CacheIndicator<SendMarketDataToApi>(new SendMarketDataToApi(), input, ref cacheSendMarketDataToApi);
		}
	}
}

namespace NinjaTrader.NinjaScript.MarketAnalyzerColumns
{
	public partial class MarketAnalyzerColumn : MarketAnalyzerColumnBase
	{
		public Indicators.SendMarketDataToApi SendMarketDataToApi()
		{
			return indicator.SendMarketDataToApi(Input);
		}

		public Indicators.SendMarketDataToApi SendMarketDataToApi(ISeries<double> input )
		{
			return indicator.SendMarketDataToApi(input);
		}
	}
}

namespace NinjaTrader.NinjaScript.Strategies
{
	public partial class Strategy : NinjaTrader.Gui.NinjaScript.StrategyRenderBase
	{
		public Indicators.SendMarketDataToApi SendMarketDataToApi()
		{
			return indicator.SendMarketDataToApi(Input);
		}

		public Indicators.SendMarketDataToApi SendMarketDataToApi(ISeries<double> input )
		{
			return indicator.SendMarketDataToApi(input);
		}
	}
}

#endregion
