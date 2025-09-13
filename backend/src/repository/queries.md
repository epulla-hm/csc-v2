# Optimal queries:

1. No CTE overhead (best performance):

```sql
SELECT
    le.id AS loan_id,
    lse2.contract_date AS origination_date,
    le.display_id,
    lsse.title as status,
    lse2.loan_amount,
    lse2.underwriting,
    lse2.first_payment_date,
    lse2.orig_final_payment_date AS final_payment_date,
    lse2.orig_final_payment_amount,
    lse2.apr,
    lse2.loan_term,
    lse2.loan_rate,
    lse2.til_payment_schedule,
    ae.address1,
    ae.address2,
    ae.city,
    ce.email,
    ce.first_name,
    ce.last_name,
    home_phone.phone AS home_phone,
    cell_phone.phone AS cell_phone,
    work_phone.phone AS work_phone,
    ae.state,
    ae.zipcode,
    cae.account_number,
    cae.account_type,
    ce.id AS customer_id,
    pae.id AS payment_account_id,
    -- Custom fields directly in main query
    MAX(CASE WHEN cfe.custom_field_id = 130 THEN cfe.custom_field_value END) AS application_id,
    MAX(CASE WHEN cfe.custom_field_id = 231 THEN cfe.custom_field_value END) AS partner,
    DATE_FORMAT(IFNULL(CONVERT_TZ(MAX(CASE WHEN cfe.custom_field_id = 237 THEN cfe.custom_field_value END), "UTC", "US/Pacific"), 0), "%Y-%m-%d") AS esign_date,
    MAX(CASE WHEN cfe.custom_field_id = 792 THEN cfe.custom_field_value END) AS tu_consumer_id
FROM loan_entity le
INNER JOIN loan_settings_entity lse ON le.settings_id = lse.id
INNER JOIN loan_sub_status_entity lsse ON lsse.id = lse.loan_sub_status_id
INNER JOIN loan_setup_entity lse2 ON lse2.loan_id = le.id
JOIN loan__customer lc ON lc.loan_id = le.id AND lc.customer_role = 'loan.customerRole.primary'
JOIN customer_entity ce ON ce.id = lc.customer_id
JOIN address_entity ae ON ae.id = ce.primary_address_id
LEFT JOIN customer_phone_entity home_phone ON home_phone.entity_id = ce.id
    AND home_phone.type = 'customer.phoneType.home'
LEFT JOIN customer_phone_entity cell_phone ON cell_phone.entity_id = ce.id
    AND cell_phone.type = 'customer.phoneType.cell'
LEFT JOIN customer_phone_entity work_phone ON work_phone.entity_id = ce.id
    AND work_phone.type = 'customer.phoneType.office'
LEFT JOIN payment_account_entity pae ON ce.id = pae.entity_id AND pae.is_primary = 1 AND pae.active = 1
LEFT JOIN checking_account_entity cae ON pae.checking_account_id = cae.id
-- Custom fields join - find the correct loan_settings for custom fields
LEFT JOIN loan_settings_entity lse_custom ON lse_custom.loan_id = le.id
LEFT JOIN custom_field__entity cfe ON cfe.entity_id = lse_custom.id
    AND cfe.entity_type = 'Entity.LoanSettings'
    AND cfe.custom_field_id IN (130, 231, 237, 792)  -- Filter early
WHERE le.id = :loan_id
GROUP BY
    le.id, lse2.contract_date, le.display_id, lsse.title, lse2.loan_amount,
    lse2.underwriting, lse2.first_payment_date, lse2.orig_final_payment_date,
    lse2.orig_final_payment_amount, lse2.apr, lse2.loan_term, lse2.loan_rate,
    lse2.til_payment_schedule, ae.address1, ae.address2, ae.city, ce.email,
    ce.first_name, ce.last_name, home_phone.phone, cell_phone.phone,
    work_phone.phone, ae.state, ae.zipcode, cae.account_number, cae.account_type,
    ce.id, pae.id
```

2. CTE with grouping, not very optimal but it's not slow

```sql
WITH loans AS (
    SELECT
        le.id AS loan_id,
        lse2.contract_date AS origination_date,
        le.display_id,
        lsse.title as status,
        lse2.loan_amount,
        lse2.underwriting,
        lse2.first_payment_date,
        lse2.orig_final_payment_date AS final_payment_date,
        lse2.orig_final_payment_amount,
        lse2.apr,
        lse2.loan_term,
        lse2.loan_rate,
        lse2.til_payment_schedule,
        ae.address1,
        ae.address2,
        ae.city,
        ce.email,
        ce.first_name,
        ce.last_name,
        home_phone.phone AS home_phone,
        cell_phone.phone AS cell_phone,
        work_phone.phone AS work_phone,
        ae.state,
        ae.zipcode,
        cae.account_number,
        cae.account_type,
        ce.id AS customer_id,
        pae.id AS payment_account_id
    FROM loan_entity le
    INNER JOIN loan_settings_entity lse ON le.settings_id = lse.id
    INNER JOIN loan_sub_status_entity lsse ON lsse.id = lse.loan_sub_status_id
    INNER JOIN loan_setup_entity lse2 ON lse2.loan_id = le.id
    JOIN loan__customer lc ON lc.loan_id = le.id AND customer_role = 'loan.customerRole.primary'
    JOIN customer_entity ce ON ce.id = lc.customer_id
    JOIN address_entity ae ON ae.id = ce.primary_address_id
    LEFT JOIN customer_phone_entity home_phone ON home_phone.entity_id = ce.id
        AND home_phone.type = 'customer.phoneType.home'
    LEFT JOIN customer_phone_entity cell_phone ON cell_phone.entity_id = ce.id
        AND cell_phone.type = 'customer.phoneType.cell'
    LEFT JOIN customer_phone_entity work_phone ON work_phone.entity_id = ce.id
        AND work_phone.type = 'customer.phoneType.office'
    LEFT JOIN payment_account_entity pae ON ce.id = pae.entity_id AND pae.is_primary = 1 AND pae.active = 1
    LEFT JOIN checking_account_entity cae ON pae.checking_account_id = cae.id
    WHERE le.id = :loan_id
),
custom_fields AS ( --  JOIN with CustomField Pivot
    SELECT
        loan_id,
        MAX(CASE WHEN cfe.custom_field_id = 130 THEN cfe.custom_field_value END) AS application_id,
        MAX(CASE WHEN cfe.custom_field_id = 231 THEN cfe.custom_field_value END) AS partner,
        DATE_FORMAT(IFNULL(CONVERT_TZ(MAX(CASE WHEN cfe.custom_field_id = 237 THEN cfe.custom_field_value END), "UTC", "US/Pacific"), 0), "%%Y-%%m-%%d") AS esign_date,
        MAX(CASE WHEN cfe.custom_field_id = 792 THEN cfe.custom_field_value END) AS tu_consumer_id
    FROM (
        SELECT
            :loan_id AS loan_id,
            cfe.custom_field_id,
            cfe.entity_type,
            cfe.custom_field_value
        FROM loan_settings_entity lse
        INNER JOIN custom_field__entity cfe ON cfe.entity_id = lse.id
            AND cfe.entity_type = 'Entity.LoanSettings'
            AND cfe.custom_field_id IN (130, 231, 237, 792)
        WHERE lse.loan_id = :loan_id
    ) as cfe
    GROUP BY loan_id
)
SELECT
    loans.*,
    custom_fields.*
FROM loans
INNER JOIN custom_fields ON custom_fields.loan_id = loans.loan_id
```
