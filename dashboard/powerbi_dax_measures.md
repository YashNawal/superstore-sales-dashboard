# Power BI DAX Measures & Data Model Guide

## Data Model
- **Fact Table**: `superstore_sales` (`Order ID`, `Order Date`, `Ship Date`, `Customer ID`, `Product ID`, `Sales`, `Quantity`, `Discount`, `Profit`)
- **Date Table**: `DimDate` marked as Date Table, joined `DimDate[Date] -> superstore_sales[Order Date]` (1:Many)

## Core DAX Measures

```dax
Total Sales = SUM(superstore_sales[Sales])

Total Profit = SUM(superstore_sales[Profit])

Total Orders = DISTINCTCOUNT(superstore_sales[Order ID])

Total Quantity = SUM(superstore_sales[Quantity])

Profit Margin % =
DIVIDE([Total Profit], [Total Sales], 0)

Average Order Value =
DIVIDE([Total Sales], [Total Orders], 0)

Average Discount % =
AVERAGE(superstore_sales[Discount])

Profitable Orders % =
DIVIDE(
    CALCULATE(DISTINCTCOUNT(superstore_sales[Order ID]), superstore_sales[Profit] > 0),
    [Total Orders],
    0
)

Sales YoY % =
VAR CurrentSales = [Total Sales]
VAR PriorSales = CALCULATE([Total Sales], SAMEPERIODLASTYEAR(DimDate[Date]))
RETURN
DIVIDE(CurrentSales - PriorSales, PriorSales, BLANK())

Profit YoY % =
VAR CurrentProfit = [Total Profit]
VAR PriorProfit = CALCULATE([Total Profit], SAMEPERIODLASTYEAR(DimDate[Date]))
RETURN
DIVIDE(CurrentProfit - PriorProfit, PriorProfit, BLANK())
```
