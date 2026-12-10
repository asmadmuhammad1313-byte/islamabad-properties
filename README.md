# Islamabad Property Portal

A Streamlit app based on the supplied property-listing program. It starts with four sample Islamabad listings and lets you add, search, update, and remove them. It also displays the sample accuracy, precision, and recall calculation from the original code.

## Run locally

```bash
python -m venv .venv
```

Activate the environment, then install and run:

```bash
pip install -r requirements.txt
streamlit run app.py
```

On Windows PowerShell, activate with:

```powershell
.\.venv\Scripts\Activate.ps1
```

## GitHub and Streamlit Community Cloud

1. Create a GitHub repository for this folder and push the project files.
2. In Streamlit Community Cloud, choose **Create app**, connect the repository, and set the entry point to `app.py`.
3. Deploy. Streamlit installs the packages listed in `requirements.txt`.

The app keeps listing changes in Streamlit session state. They persist while that app session is active, but reset when the session or app process restarts. Add a database or persistent storage service if you need listings shared across users or retained permanently.

## About the model metrics

The metrics tab uses the six fixed actual/predicted values supplied in the example. They demonstrate the metric calculations; they do not represent a trained model or evaluate the live property listings.
