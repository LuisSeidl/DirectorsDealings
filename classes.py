from datetime import date, datetime

date_format = '%d.%m.%Y'
timestamp_format = '%d.%m.%Y'

class BafinData:
    emittent: str
    bafin_id: str
    isin: str
    reporting_entity: str
    position: str
    asset_type: str
    position_type: str
    average_price: float
    aggregated_volume: float
    date_of_notification: date
    date_of_transaction: date
    place_of_transaction: str
    timestamp_of_activation: datetime

    def __init__(self, emittent, 
                 bafin_id, isin, 
                 reporting_entity, position, 
                 asset_type, position_type,
                 average_price: str, aggregated_volume: str, 
                 date_of_notification: str, 
                 date_of_transaction: str, 
                 place_of_transaction: str, 
                 timestamp_of_activation: str):
        self.emittent = emittent
        self.bafin_id = bafin_id
        self.isin = isin
        self.reporting_entity = reporting_entity
        self.position = position
        self.asset_type = asset_type
        self. position_type = position_type
        self.average_price = float(average_price[:-4].replace(',','.')) #Remove ' EUR' and convert 'XX,XX'to float
        self.aggregated_volume = float(aggregated_volume[:-4].replace(',','.'))
        # TODO: check Date/Timestamp handling BaFin and add these