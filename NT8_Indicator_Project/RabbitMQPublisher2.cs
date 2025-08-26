using RabbitMQ.Client;
using Newtonsoft.Json;
using System;
using System.Text;

//This namespace holds Indicators in this folder and is required. Do not change it. 
namespace NinjaTrader.NinjaScript.Indicators
{
	public class RabbitMQPublisher2 : Indicator
	{
		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"Indicador para comunicar datos a Visual Studio";
				Name										= "RabbitMQPublisher2";
				Calculate									= Calculate.OnBarClose;
				IsOverlay									= false;
				DisplayInDataBox							= true;
				DrawOnPricePanel							= true;
				DrawHorizontalGridLines						= true;
				DrawVerticalGridLines						= true;
				PaintPriceMarkers							= true;
				ScaleJustification							= NinjaTrader.Gui.Chart.ScaleJustification.Right;
				//Disable this property if your indicator requires custom values that cumulate with each new market data event. 
				//See Help Guide for additional information.
				IsSuspendedWhileInactive					= true;
			}
			else if (State == State.Configure)
			{
			}
		}

		protected override void OnBarUpdate()
		{
			try
			{
				// Crear conexión con RabbitMQ
				var factory = new ConnectionFactory() { HostName = "localhost" };
				using(var connection = factory.CreateConnection())
				using(var channel = connection.CreateModel())
				{
					// Crear exchange tipo fanout
					channel.ExchangeDeclare(exchange: "nt8_prices", type: "fanout");

					// Crear mensaje estructurado con más información
					var priceData = new
					{
						symbol = Instrument.FullName,
						timeframe = BarsPeriodType.ToString(),
						datetime = Time[0].ToString("yyyy-MM-dd HH:mm:ss"),
						open = Open[0],
						high = High[0],
						low = Low[0],
						close = Close[0],
						volume = Volume[0],
						price = Close[0] // Para compatibilidad con el código simple
					};

					// Convertir a JSON
					string jsonMessage = JsonConvert.SerializeObject(priceData);
					var body = Encoding.UTF8.GetBytes(jsonMessage);

					// Publicar mensaje
					channel.BasicPublish(exchange: "nt8_prices", routingKey: "", basicProperties: null, body: body);
				}
			}
			catch(Exception ex)
			{
				Print("Error RabbitMQ: " + ex.Message);
			}
		}
	}
}

#region NinjaScript generated code. Neither change nor remove.

namespace NinjaTrader.NinjaScript.Indicators
{
	public partial class Indicator : NinjaTrader.Gui.NinjaScript.IndicatorRenderBase
	{
		private RabbitMQPublisher2[] cacheRabbitMQPublisher2;
		public RabbitMQPublisher2 RabbitMQPublisher2()
		{
			return RabbitMQPublisher2(Input);
		}

		public RabbitMQPublisher2 RabbitMQPublisher2(ISeries<double> input)
		{
			if (cacheRabbitMQPublisher2 != null)
				for (int idx = 0; idx < cacheRabbitMQPublisher2.Length; idx++)
					if (cacheRabbitMQPublisher2[idx] != null &&  cacheRabbitMQPublisher2[idx].EqualsInput(input))
						return cacheRabbitMQPublisher2[idx];
			return CacheIndicator<RabbitMQPublisher2>(new RabbitMQPublisher2(), input, ref cacheRabbitMQPublisher2);
		}
	}
}

namespace NinjaTrader.NinjaScript.MarketAnalyzerColumns
{
	public partial class MarketAnalyzerColumn : MarketAnalyzerColumnBase
	{
		public Indicators.RabbitMQPublisher2 RabbitMQPublisher2()
		{
			return indicator.RabbitMQPublisher2(Input);
		}

		public Indicators.RabbitMQPublisher2 RabbitMQPublisher2(ISeries<double> input )
		{
			return indicator.RabbitMQPublisher2(input);
		}
	}
}

namespace NinjaTrader.NinjaScript.Strategies
{
	public partial class Strategy : NinjaTrader.Gui.NinjaScript.StrategyRenderBase
	{
		public Indicators.RabbitMQPublisher2 RabbitMQPublisher2()
		{
			return indicator.RabbitMQPublisher2(Input);
		}

		public Indicators.RabbitMQPublisher2 RabbitMQPublisher2(ISeries<double> input )
		{
			return indicator.RabbitMQPublisher2(input);
		}
	}
}

#endregion
