# DirectorsDealings

Utilizing governement endpoints to analyze whether following insider trades can beat the market

In most countries politicians and high ranking employees with access to insider information have to declare whey they buy/sell assets.

Depending on the country, these people have a max time in which they need to declare their positions.

The following countries and data points are used:

|Country | Endpoint | Tracks|
|--------|----------|-------|
|Germany |[BaFin](https://portal.mvp.bafin.de/database/DealingsInfo/) | Executive trades based on German Art. 19 MAR (Marktmissbrauchsverordnung) |

The price of the underlying stocks are also stored daily based on data from yahoo finance

The [main program](main.py) will be executed every day and uploads insider trades and price movements of the underlying assets into a database.

Once enough data is stored, we can start analysing it.
