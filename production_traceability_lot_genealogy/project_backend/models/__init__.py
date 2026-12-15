from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .lot import Lot
from .production_order import ProductionOrder
from .serial import Serial
from .genealogy_link import GenealogyLink
from .shipment import Shipment
from .shipment_line import ShipmentLine
