from __future__ import annotations

from decimal import Decimal
from typing import Annotated, List, Optional
from pydantic import BaseModel, Field, ConfigDict


# ---------- Reusable annotated types (Pylance-friendly) ----------

Currency = Annotated[str, Field(pattern=r"^[A-Z]{3}$")]        # e.g. "EUR"
Locale = Annotated[str, Field(min_length=2, max_length=10)]    # e.g. "es-ES"
PeriodCode = Annotated[str, Field(min_length=1, max_length=8)] # e.g. "P1", "P2", "ALL"

Money = Annotated[Decimal, Field(max_digits=12, decimal_places=4)]
Money6 = Annotated[Decimal, Field(max_digits=12, decimal_places=6)]  # for unit prices with more precision
Rate = Annotated[Decimal, Field(max_digits=6, decimal_places=6)]     # e.g. 0.10 for 10%


# ---------- Leaf / small blocks first (no forward refs needed) ----------

class AnalysisNotes(BaseModel):
    model_config = ConfigDict(extra="ignore")
    summary: Optional[str] = None


class VatBreakdown(BaseModel):
    model_config = ConfigDict(extra="ignore")
    vat_rate_decimal: Optional[Rate] = None      # 0.10 for 10%
    vat_base_eur: Optional[Money] = None
    vat_amount_eur: Optional[Money] = None


class ElectricityTax(BaseModel):
    model_config = ConfigDict(extra="ignore")
    concept_name: Optional[str] = None
    concept_type: Optional[str] = None
    taxable_base_eur: Optional[Money] = None
    tax_rate_decimal: Optional[Rate] = None
    amount_eur: Optional[Money] = None


class ConceptAmount(BaseModel):
    model_config = ConfigDict(extra="ignore")
    concept_name: Optional[str] = None
    concept_type: Optional[str] = None
    amount_eur: Optional[Money] = None


class PowerCostDetail(BaseModel):
    model_config = ConfigDict(extra="ignore")
    period_code: Optional[PeriodCode] = None
    days: Optional[int] = None
    unit_price_eur_per_kw_day: Optional[Money6] = None
    cost_eur: Optional[Money] = None


class ConsumptionDetail(BaseModel):
    model_config = ConfigDict(extra="ignore")
    period_code: Optional[PeriodCode] = None
    kwh_billed: Optional[Money6] = None                # kWh can have decimals; reuse Money6 for precision
    unit_price_eur_per_kwh: Optional[Money6] = None
    cost_eur: Optional[Money] = None


class MeteringDetails(BaseModel):
    model_config = ConfigDict(extra="ignore")
    billed_matches_metered: Optional[bool] = None
    total_kwh_metered: Optional[Money6] = None
    consumption_adjustment_kwh: Optional[Money6] = None
    metered_split: Optional[List[dict]] = None         # keep flexible
    billed_split: Optional[List[dict]] = None
    adjustment_split: Optional[List[dict]] = None


class ConsumptionTerm(BaseModel):
    model_config = ConfigDict(extra="ignore")
    is_flat_rate_tariff: Optional[bool] = None
    total_kwh_billed: Optional[Money6] = None
    total_energy_cost_eur: Optional[Money] = None
    consumption_details: Optional[List[ConsumptionDetail]] = None
    metering_details: Optional[MeteringDetails] = None


class PowerTerm(BaseModel):
    model_config = ConfigDict(extra="ignore")
    total_power_cost_eur: Optional[Money] = None
    contracted_power: Optional[List[dict]] = None      # [{period_code, contracted_kW}], kept generic as dict
    cost_details: Optional[List[PowerCostDetail]] = None


class TaxesAndVat(BaseModel):
    model_config = ConfigDict(extra="ignore")
    electricity_tax: Optional[ElectricityTax] = None
    mandated_fees: Optional[List[ConceptAmount]] = None
    vat_breakdown: Optional[List[VatBreakdown]] = None
    total_vat_eur: Optional[Money] = None


class ItemizedCosts(BaseModel):
    model_config = ConfigDict(extra="ignore")
    consumption_term: Optional[ConsumptionTerm] = None
    power_term: Optional[PowerTerm] = None
    compensation_and_adjustments: Optional[List[ConceptAmount]] = None
    taxes_and_vat: Optional[TaxesAndVat] = None
    other_concepts: Optional[List[ConceptAmount]] = None


class BillingSummary(BaseModel):
    """Compact totals; names match the simplified template."""
    model_config = ConfigDict(extra="ignore")

    energy_power_gross_eur: Optional[Money] = None
    compensation_eur: Optional[Money] = None
    electricity_cost_eur: Optional[Money] = None
    taxes_eur: Optional[Money] = None
    total_due_eur: Optional[Money] = None

    pre_ie_eur: Optional[Money] = None
    ie_tax_eur: Optional[Money] = None
    pre_vat_eur: Optional[Money] = None
    vat_eur: Optional[Money] = None


class CustomerDetails(BaseModel):
    model_config = ConfigDict(extra="ignore")

    class BillingAddress(BaseModel):
        model_config = ConfigDict(extra="ignore")
        street: Optional[str] = None
        postal_code: Optional[str] = None
        city: Optional[str] = None
        province: Optional[str] = None
        country: Optional[str] = None

    name: Optional[str] = None
    tax_id: Optional[str] = None
    customer_number: Optional[str] = None
    billing_address: Optional[BillingAddress] = None


class SupplyDetails(BaseModel):
    model_config = ConfigDict(extra="ignore")
    cups_code: Optional[str] = None
    tariff_name: Optional[str] = None
    self_consumption_type: Optional[str] = None


class InvoiceDetails(BaseModel):
    model_config = ConfigDict(extra="ignore")

    class BillingPeriod(BaseModel):
        model_config = ConfigDict(extra="ignore")
        start_date: Optional[str] = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")
        end_date: Optional[str] = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")
        days: Optional[int] = None

    invoice_number: Optional[str] = None
    supplier_name: Optional[str] = None
    supplier_tax_id: Optional[str] = None
    issue_date: Optional[str] = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    charge_date: Optional[str] = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    access_toll: Optional[str] = None
    reference_number: Optional[str] = None
    billing_period: Optional[BillingPeriod] = None


# ---------- Core and batch ----------

class Invoice(BaseModel):
    """Single invoice with structured fields (template-aligned)."""
    model_config = ConfigDict(extra="ignore")

    id: Optional[str] = Field(default=None, description="Internal invoice identifier")
    currency: Currency = Field(default="EUR")
    locale: Locale = Field(default="es-ES")

    invoice_details: InvoiceDetails
    customer_details: Optional[CustomerDetails] = None
    supply_details: Optional[SupplyDetails] = None

    billing_summary: BillingSummary
    itemized_costs: ItemizedCosts

    analysis_notes: Optional[AnalysisNotes] = None
    warnings: Optional[List[str]] = None


class InvoicesBatch(BaseModel):
    """Structured output container for one or more invoices."""
    model_config = ConfigDict(extra="ignore")
    invoices: List[Invoice]
