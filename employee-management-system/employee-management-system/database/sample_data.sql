-- Sample data so the app has something to show. Safe to run more than once.
USE employee_db;

INSERT IGNORE INTO departments (name, location) VALUES
    ('Engineering',     'Visakhapatnam'),
    ('Human Resources', 'Hyderabad'),
    ('Sales',           'Bengaluru'),
    ('Finance',         'Chennai'),
    ('Marketing',       'Mumbai');

INSERT IGNORE INTO employees
    (first_name, last_name, email, phone, job_title, department_id, salary, hire_date, status)
VALUES
    ('Ananya',  'Reddy',   'ananya.reddy@example.com',   '9876500001', 'Senior Software Engineer', (SELECT id FROM departments WHERE name = 'Engineering'),     1450000, '2021-06-14', 'Active'),
    ('Rahul',   'Sharma',  'rahul.sharma@example.com',   '9876500002', 'Backend Developer',        (SELECT id FROM departments WHERE name = 'Engineering'),      980000, '2022-09-01', 'Active'),
    ('Priya',   'Nair',    'priya.nair@example.com',     '9876500003', 'QA Engineer',              (SELECT id FROM departments WHERE name = 'Engineering'),      720000, '2023-02-20', 'Active'),
    ('Kiran',   'Varma',   'kiran.varma@example.com',    '9876500004', 'DevOps Engineer',          (SELECT id FROM departments WHERE name = 'Engineering'),     1100000, '2020-11-09', 'On leave'),
    ('Meera',   'Iyer',    'meera.iyer@example.com',     '9876500005', 'HR Manager',               (SELECT id FROM departments WHERE name = 'Human Resources'), 1250000, '2019-03-25', 'Active'),
    ('Arjun',   'Patel',   'arjun.patel@example.com',    '9876500006', 'Recruiter',                (SELECT id FROM departments WHERE name = 'Human Resources'),  540000, '2023-07-10', 'Active'),
    ('Sneha',   'Kulkarni','sneha.kulkarni@example.com', '9876500007', 'Sales Executive',          (SELECT id FROM departments WHERE name = 'Sales'),            610000, '2022-01-17', 'Active'),
    ('Vikram',  'Singh',   'vikram.singh@example.com',   '9876500008', 'Regional Sales Manager',   (SELECT id FROM departments WHERE name = 'Sales'),           1320000, '2018-08-06', 'Active'),
    ('Divya',   'Menon',   'divya.menon@example.com',    '9876500009', 'Accountant',               (SELECT id FROM departments WHERE name = 'Finance'),          690000, '2021-12-01', 'Active'),
    ('Suresh',  'Babu',    'suresh.babu@example.com',    '9876500010', 'Finance Analyst',          (SELECT id FROM departments WHERE name = 'Finance'),          830000, '2020-05-18', 'Resigned'),
    ('Lakshmi', 'Rao',     'lakshmi.rao@example.com',    '9876500011', 'Marketing Lead',           (SELECT id FROM departments WHERE name = 'Marketing'),       1180000, '2019-10-28', 'Active'),
    ('Rohit',   'Gupta',   'rohit.gupta@example.com',    '9876500012', 'Content Strategist',       (SELECT id FROM departments WHERE name = 'Marketing'),        560000, '2024-04-03', 'Active');
