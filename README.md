Lab 5 Assignment 1
===================

Application:
Memos

EC2:
http://65.2.80.115

Database:
Amazon RDS PostgreSQL

Database:
memos

Port:
5432

Architecture:
Internet
   ↓
EC2 Memos
   ↓
EC2 Security Group
   ↓
RDS PostgreSQL

Security:
RDS inbound PostgreSQL 5432 is allowed only
from the EC2 Security Group.

CRUD:
Create - demonstrated
Read - demonstrated
Update - demonstrated
Delete - demonstrated