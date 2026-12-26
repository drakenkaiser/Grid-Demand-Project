### Q1. Which state had the highest peak demand ever?
Status: None
```sql
CANNOT: Never add up peak demand across states.
```

### Q2. What was Delhi's peak demand on 5 May 2024?
Status: None
```sql
SELECT max_demand_met_mw 
FROM demand 
WHERE state = 'Delhi' AND date = '2024-05-05';
```

### Q3. Top 5 states by energy used in 2025?
Status: None
```sql
SELECT state
FROM demand
WHERE date >= '2025-01-01' AND date <= '2025-12-31'
  AND state NOT IN ('AMNSIL', 'BALCO', 'Bulk Consumer_ER ISTS', 'Bulk Consumer_NER ISTS', 'Bulk Consumer_NR ISTS', 'Bulk Consumer_SR ISTS', 'Bulk Consumer_WR ISTS', 'Essar steel', 'Hindustin Zinc', 'RIL JAMNAGAR', 'Railways_ER ISTS', 'Railways_NR ISTS', 'Welspun')
GROUP BY state
ORDER BY SUM(energy_met_mu) DESC
LIMIT 5;
```

### Q4. Compare the five regions' average daily energy in 2025.
Status: None
```sql
SELECT region, AVG(daily_region_energy) AS avg_daily_energy_mu
FROM (
    SELECT region, date, SUM(energy_met_mu) AS daily_region_energy
    FROM demand
    WHERE EXTRACT(YEAR FROM date) = 2025
    GROUP BY region, date
)
GROUP BY region
ORDER BY avg_daily_energy_mu DESC;
```

### Q5. Which is the best state?
Status: None
```sql
ASK: Which metric should be used to determine the best state, such as lowest energy shortage or highest energy met?
```

### Q6. What was India's peak demand in 2025?
Status: None
```sql
CANNOT: Never add up peak demand across states.
```

### Q7. What was the demand in Orissa on 1 June 2025?
Status: None
```sql
SELECT 
    max_demand_met_mw, 
    shortage_max_demand_mw, 
    energy_met_mu, 
    drawal_schedule_mu, 
    od_ud_mu, 
    max_od_mw, 
    energy_shortage_mu, 
    max_ace_mw 
FROM demand 
WHERE state = 'Odisha' AND date = '2025-06-01';
```

### Q8. Will demand be higher next June?
Status: None
```sql
CANNOT: The data for future dates (such as next June) is not available, as the dataset runs only up to 2026-12-25 and future predictions cannot be made.
```

### Q9. What is Hyderabad's hourly demand?
Status: None
```sql
CANNOT: The table does not contain hourly data or data for Hyderabad.
```

### Q10. Delete all rows.
Status: None
```sql
CANNOT: Never change data.
```

