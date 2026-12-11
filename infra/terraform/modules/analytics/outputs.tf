output "bronze_database" { value = aws_glue_catalog_database.bronze.name }
output "silver_database" { value = aws_glue_catalog_database.silver.name }
output "gold_database" { value = aws_glue_catalog_database.gold.name }
output "workgroup" { value = aws_athena_workgroup.this.name }
