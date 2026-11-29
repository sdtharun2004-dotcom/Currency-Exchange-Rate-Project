# Automated Currency Exchange Rate Data Acquisition and Preprocessing Using Python and SQLite

## Problem Statement

Currency exchange rates change regularly due to economic and market conditions.

Collecting exchange rates manually can be time-consuming, and previously downloaded datasets may become outdated.

Another challenge is maintaining historical records without introducing duplicate or inconsistent data.

This project addresses these issues by creating an automated system for collecting, processing and storing currency exchange rates.

##  Project Objectives

The main objectives are:

1. Connect to ExchangeRate-API using a secure API key.
2. Retrieve the latest available currency exchange rates.
3. Convert JSON data into a Pandas DataFrame.
4. Clean and validate exchange rate records.
5. Store processed data in SQLite and CSV format.
6. Verify the stored data using SQL queries.
7. Implement unit tests and database integration testing.
8. Visualise exchange rates using Python.
9. Schedule daily data collection using GitHub Actions.


##  Data Acquisition

The project connects to ExchangeRate-API using Python's Requests library.

The euro (EUR) is selected as the base currency.

Five target currencies are used:

- USD – United States Dollar
- GBP – British Pound
- INR – Indian Rupee
- CAD – Canadian Dollar
- AUD – Australian Dollar

The API returns JSON containing currency codes, exchange rates and update timestamps.

The program extracts the required fields and creates a structured DataFrame.

## Data Preprocessing

Data preprocessing is performed using Pandas.

The pipeline includes:

- Converting exchange rate values into numerical format.
- Checking for invalid or missing values.
- Removing duplicate currency records.
- Validating that exchange rates are positive.
- Recording the API update date and collection timestamp.

Each record is identified using the date, base currency and target currency.

This helps prevent duplicate observations in the historical dataset.

##  Data Visualisation

Matplotlib and Seaborn are used to visualise the collected data.

The project includes:

- A bar chart comparing exchange rates against EUR.
- A line chart for analysing EUR-to-USD rates over time.
- An interactive currency converter using Python widgets.

The historical line chart becomes more useful as additional daily observations are collected.

##  Testing

Testing is included to verify the reliability of the pipeline.

### Unit Testing

Four unit tests were developed to check:

1. Duplicate record removal.
2. Missing-value handling.
3. Inverse exchange rate calculation.
4. Validation of invalid exchange rates.

The four unit tests passed during Google Colab testing.

### Integration Testing

A database integration test checks whether Python can retrieve exchange rate records stored in SQLite.

This test passed during the notebook demonstration.

Further frontend-to-backend testing can be performed through the interactive currency converter.

## 10. GitHub Actions Automation

GitHub Actions is used to schedule automatic currency exchange rate updates.

The workflow file is located at:

`.github/workflows/update_currency.yml`

The main Python script is:

`update_currency.py`

### Automation Process

1. GitHub Actions starts the scheduled workflow.
2. The Python script retrieves the API key from GitHub Secrets.
3. The script requests the latest available EUR exchange rates.
4. The returned JSON is converted into structured records.
5. Records are validated and combined with previous observations.
6. Duplicate observations are removed.
7. The CSV and SQLite database are updated.
8. GitHub Actions attempts to commit and push the updated files to the repository.


##  Project Limitations

The API does not provide continuously changing exchange rates on the free plan.

New exchange rates depend on the provider's publication schedule.

The initial dataset contains a limited number of historical observations, so detailed trend analysis requires additional collection dates.

The automation also depends on successful GitHub Actions execution, API availability and repository write permissions.

##  Future Improvements

Possible improvements include:

- Collecting longer historical exchange rate datasets.
- Adding more base and target currencies.
- Creating interactive dashboards.
- Adding comprehensive end-to-end testing.
- Monitoring and reporting automation failures.
- Developing more advanced exchange rate trend analysis.

##  Conclusion

This project demonstrates how Python can be used to build a data acquisition, preprocessing and storage pipeline.

ExchangeRate-API provides currency data, Pandas processes the information, and SQLite stores the records.

Unit tests and database verification help check the system's correctness.

GitHub Actions provides scheduled automation, allowing the pipeline to collect new observations without manually opening Google Colab.

The project provides practical experience in API integration, data preprocessing, relational databases, testing and workflow automation.

## . References and Attribution

- ExchangeRate-API: https://www.exchangerate-api.com/
- Python: https://www.python.org/
- Pandas: https://pandas.pydata.org/
- SQLite: https://www.sqlite.org/
- GitHub Actions: https://docs.github.com/en/actions
- Google Colab: https://colab.research.google.com/

