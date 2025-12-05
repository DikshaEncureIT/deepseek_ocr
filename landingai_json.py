# Install the LandingAI ADE SDK by
# pip install landingai-ade
from __future__ import annotations

import os
from io import BytesIO
from pathlib import Path

from landingai_ade import LandingAIADE
from landingai_ade.lib import pydantic_to_json_schema

from typing import List
from pydantic import BaseModel, Field
class LenderInputs(BaseModel):
    lenderEstabFeeIncGst: str = Field(
        ...,
        description="The lender's establishment fee including GST.",
        title='Lender Establishment Fee (inc GST)',
    )
    rate: str = Field(..., description='Interest rate per annum.', title='Rate')
    lineFee: str = Field(
        ..., description='Fee for the line of credit.', title='Line Fee'
    )
    loanTerm: str = Field(..., description='Duration of the loan.', title='Loan Term')
    brokerageFeeIncGst: str = Field(
        ..., description='Brokerage fee including GST.', title='Brokerage Fee (inc GST)'
    )
class SiteInputs(BaseModel):
    purchasePriceOfSite: str = Field(
        ...,
        description='The purchase price of the site.',
        title='Purchase Price of Site',
    )
    asIsValueOfSite: str = Field(
        ..., description="The 'as is' value of the site.", title='As Is Value of Site'
    )
class PreSettlementCost(BaseModel):
    costName: str = Field(
        ..., description='Name of the pre-settlement cost item.', title='Cost Name'
    )
    lender: str = Field(..., description='Cost attributed to lender.', title='Lender')
    borrower: str = Field(
        ..., description='Cost attributed to borrower.', title='Borrower'
    )
    total: str = Field(..., description='Total cost for the item.', title='Total')
    perLot: str = Field(..., description='Cost per lot for the item.', title='Per Lot')
class StockDescriptionItem(BaseModel):
    stockType: str = Field(
        ..., description='Type of stock (e.g., 1 Br, 2 bed, etc.).', title='Stock Type'
    )
    noLots: str = Field(
        ..., description='Number of lots for this stock type.', title='Number of Lots'
    )
    grossRevenue: str = Field(
        ..., description='Gross revenue for this stock type.', title='Gross Revenue'
    )
    perLot: str = Field(
        ..., description='Revenue per lot for this stock type.', title='Per Lot'
    )
    notes: str = Field(
        ..., description='Additional notes or description.', title='Notes'
    )
class SettlementDistributionItem(BaseModel):
    itemName: str = Field(
        ..., description='Name of the settlement distribution item.', title='Item Name'
    )
    lender: str = Field(..., description='Value attributed to lender.', title='Lender')
    borrower: str = Field(
        ..., description='Value attributed to borrower.', title='Borrower'
    )
    total: str = Field(..., description='Total value for the item.', title='Total')
    perLot: str = Field(..., description='Value per lot for the item.', title='Per Lot')
class MarkdownDocumentFieldExtractionSchema(BaseModel):
    lenderInputs: LenderInputs = Field(
        ...,
        description='Key lender-related input fields from the document.',
        title='Lender Inputs',
    )
    siteInputs: SiteInputs = Field(
        ...,
        description='Key site-related input fields from the document.',
        title='Site Inputs',
    )
    preSettlementCosts: List[PreSettlementCost] = Field(
        ...,
        description='Major pre-settlement cost items and their totals.',
        title='Pre Settlement Costs',
    )
    stockDescription: List[StockDescriptionItem] = Field(
        ...,
        description='Summary of stock types, lots, and gross revenue.',
        title='Stock Description',
    )
    settlementDistribution: List[SettlementDistributionItem] = Field(
        ...,
        description='Major settlement distribution items and their values.',
        title='Settlement Distribution',
    )

# Convert to JSON schema
schema = pydantic_to_json_schema(MarkdownDocumentFieldExtractionSchema)

# Use with the SDK
client = LandingAIADE(
  # Put your API key in the environment variable VISION_AGENT_API_KEY
  apikey="MDVoc3RnNGQ0Nm9rdjhkN2Qya2MxOnZkcTlQZnJQUnNJM3VXeHAwRWI3cGpRR29XMm00U0Qw",
)

parse_response = client.parse(
  document=Path("/home/diksha-encureitlp43/Documents/EncureIT/deepseekocr/input/ocr_dummy_excel.xlsx"),
  model="dpt-2",
)

extract_response = client.extract(
  schema=schema,
  markdown=BytesIO(parse_response.markdown.encode('utf-8')),
)

print(extract_response)
