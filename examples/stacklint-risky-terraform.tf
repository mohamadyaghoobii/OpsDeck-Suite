resource "aws_db_instance" "main" {
  identifier          = "payments-db"
  engine              = "postgres"
  instance_class      = "db.t3.medium"
  publicly_accessible = true
  storage_encrypted   = false
}

resource "aws_security_group" "db" {
  name = "payments-db-sg"

  ingress {
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_s3_bucket" "exports" {
  bucket = "payments-exports"
  acl    = "public-read"
}
