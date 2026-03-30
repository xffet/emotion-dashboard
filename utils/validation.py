from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

import pandas as pd

INDICATOR_HISTORY_REQUIRED_COLUMNS = [
    "date",
    "indicator_id",
    "indicator_name",
    "display_value",
    "formula",
    "description",
    "sample_count",
    "value",
]

STOCK_OPTIONAL_REQUIRED_COLUMNS = [
    "symbol", "instrument_name", "trade_date", "is_limit_up", "hit_limit_up", "is_broken_limit",
    "break_up_count", "limit_up_start_time", "limit_up_end_time", "consecutive_limit_days",
    "prev_is_limit_up", "prev_is_limit_down", "is_nuclear_button", "daily_close_return",
]


@dataclass
class ValidationResult:
    ok: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class CombinedValidationResult:
    indicator_history: ValidationResult
    stock_details: ValidationResult

    @property
    def ok(self) -> bool:
        return self.indicator_history.ok

    @property
    def errors(self) -> list[str]:
        return [*self.indicator_history.errors, *self.stock_details.errors]

    @property
    def warnings(self) -> list[str]:
        return [*self.indicator_history.warnings, *self.stock_details.warnings]


def _missing_columns(columns: Iterable[str], required: Iterable[str]) -> list[str]:
    existing = set(columns)
    return [column for column in required if column not in existing]


def validate_indicator_history_df(df: pd.DataFrame) -> ValidationResult:
    errors: list[str] = []
    missing = _missing_columns(df.columns, INDICATOR_HISTORY_REQUIRED_COLUMNS)
    if missing:
        errors.append("dashboard_indicator_history.csv is missing required columns: " + ", ".join(missing))
    return ValidationResult(ok=not errors, errors=errors)


def validate_stock_details_df(df: pd.DataFrame | None) -> ValidationResult:
    if df is None:
        return ValidationResult(ok=True, warnings=["未加载股票明细 CSV，样本下钻功能将不可用。"])
    missing = _missing_columns(df.columns, STOCK_OPTIONAL_REQUIRED_COLUMNS)
    if missing:
        return ValidationResult(ok=True, warnings=["股票明细 CSV 缺少部分证据字段，部分下钻功能可能不可用: " + ", ".join(missing)])
    return ValidationResult(ok=True)


def combine_validation(indicator_history_df: pd.DataFrame, stock_details_df: pd.DataFrame | None) -> CombinedValidationResult:
    return CombinedValidationResult(
        indicator_history=validate_indicator_history_df(indicator_history_df),
        stock_details=validate_stock_details_df(stock_details_df),
    )
