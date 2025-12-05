import streamlit as st
import pickle
import pandas as pd
import numpy as np
from io import BytesIO
import os

# Set page configuration
st.set_page_config(
    page_title="Pickle File Explorer",
    page_icon="📁",
    layout="wide"
)

# Title and description
st.title("📁 Pickle File Explorer")
st.markdown("Upload and explore your pickle file contents")

# File upload section
uploaded_file = st.file_uploader("random_forest_model.pkl", type=['pkl', 'pickle'])

def load_pickle_file(file):
    """Load pickle file safely"""
    try:
        data = pickle.load(file)
        return data
    except Exception as e:
        st.error(f"Error loading pickle file: {str(e)}")
        return None

def display_data(data, depth=0):
    """Recursively display data with proper formatting"""
    if depth > 10:  # Prevent infinite recursion
        return "Data structure too deep to display completely"
    
    if data is None:
        return "None"
    
    data_type = type(data).__name__
    
    # Handle different data types
    if isinstance(data, (pd.DataFrame, pd.Series)):
        return display_pandas_data(data)
    elif isinstance(data, np.ndarray):
        return display_numpy_array(data)
    elif isinstance(data, dict):
        return display_dict(data, depth)
    elif isinstance(data, list):
        return display_list(data, depth)
    elif isinstance(data, tuple):
        return display_tuple(data, depth)
    elif isinstance(data, (str, int, float, bool)):
        return f"`{data}`"
    else:
        return f"Object of type `{data_type}`: `{str(data)}`"

def display_pandas_data(data):
    """Display pandas DataFrame or Series"""
    if isinstance(data, pd.DataFrame):
        st.subheader("📊 DataFrame")
        st.write(f"Shape: {data.shape}")
        st.dataframe(data)
        
        # Show basic statistics
        st.subheader("📈 Basic Statistics")
        st.write(data.describe())
        
        # Show data types
        st.subheader("🔧 Data Types")
        st.write(data.dtypes)
        
    elif isinstance(data, pd.Series):
        st.subheader("📈 Series")
        st.write(f"Length: {len(data)}")
        st.write(data)
        
    return ""

def display_numpy_array(data):
    """Display numpy array"""
    st.subheader("🔢 NumPy Array")
    st.write(f"Shape: {data.shape}")
    st.write(f"Data type: {data.dtype}")
    st.write(f"Sample values:")
    st.code(data)
    return ""

def display_dict(data, depth):
    """Display dictionary"""
    st.subheader("📚 Dictionary")
    st.write(f"Number of keys: {len(data)}")
    
    for key, value in data.items():
        with st.expander(f"Key: `{key}` (type: {type(value).__name__})"):
            display_data(value, depth + 1)
    return ""

def display_list(data, depth):
    """Display list"""
    st.subheader("📋 List")
    st.write(f"Length: {len(data)}")
    
    for i, item in enumerate(data[:50]):  # Show first 50 items
        with st.expander(f"Item {i} (type: {type(item).__name__})"):
            display_data(item, depth + 1)
    
    if len(data) > 50:
        st.info(f"Showing first 50 of {len(data)} items")
    return ""

def display_tuple(data, depth):
    """Display tuple"""
    st.subheader("📦 Tuple")
    st.write(f"Length: {len(data)}")
    
    for i, item in enumerate(data):
        with st.expander(f"Item {i} (type: {type(item).__name__})"):
            display_data(item, depth + 1)
    return ""

def get_file_info(data):
    """Get information about the loaded data"""
    info = {
        "Data Type": type(data).__name__,
        "Size in Memory": f"{get_size(data)} bytes"
    }
    
    if isinstance(data, pd.DataFrame):
        info.update({
            "Shape": data.shape,
            "Columns": list(data.columns),
            "Memory Usage": f"{data.memory_usage(deep=True).sum()} bytes"
        })
    elif isinstance(data, np.ndarray):
        info.update({
            "Shape": data.shape,
            "Data Type": str(data.dtype),
            "Dimensions": data.ndim
        })
    elif isinstance(data, dict):
        info["Number of Keys"] = len(data)
    elif isinstance(data, (list, tuple)):
        info["Length"] = len(data)
    
    return info

def get_size(obj):
    """Get size of object in bytes"""
    try:
        return len(pickle.dumps(obj))
    except:
        return "Unable to calculate"

def download_data(data):
    """Create download button for the data"""
    try:
        # Convert to different formats for download
        buffer = BytesIO()
        pickle.dump(data, buffer)
        buffer.seek(0)
        
        return buffer
    except Exception as e:
        st.error(f"Error creating download: {str(e)}")
        return None

# Main application logic
if uploaded_file is not None:
    # Load the pickle file
    with st.spinner("Loading pickle file..."):
        data = load_pickle_file(uploaded_file)
    
    if data is not None:
        # Display success message
        st.success("✅ Pickle file loaded successfully!")
        
        # Create tabs for different views
        tab1, tab2, tab3 = st.tabs(["📊 Data Preview", "🔍 File Info", "💾 Export"])
        
        with tab1:
            # Data preview
            st.header("Data Preview")
            display_data(data)
        
        with tab2:
            # File information
            st.header("File Information")
            info = get_file_info(data)
            
            for key, value in info.items():
                st.write(f"**{key}:** {value}")
            
            # Show raw data structure for complex objects
            st.subheader("Raw Structure")
            with st.expander("View raw data structure"):
                st.code(f"Type: {type(data)}")
                st.code(f"Content preview: {str(data)[:500]}...")
        
        with tab3:
            # Export options
            st.header("Export Data")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                # Download as pickle
                st.subheader("Download as Pickle")
                download_buffer = download_data(data)
                if download_buffer:
                    st.download_button(
                        label="📥 Download Pickle",
                        data=download_buffer,
                        file_name="exported_data.pkl",
                        mime="application/octet-stream"
                    )
            
            with col2:
                # Export as CSV (if pandas DataFrame)
                if isinstance(data, pd.DataFrame):
                    st.subheader("Export as CSV")
                    csv = data.to_csv(index=False)
                    st.download_button(
                        label="📥 Download CSV",
                        data=csv,
                        file_name="exported_data.csv",
                        mime="text/csv"
                    )
                else:
                    st.info("CSV export available for DataFrames only")
            
            with col3:
                # Export as JSON (if possible)
                st.subheader("Export as JSON")
                try:
                    if isinstance(data, (pd.DataFrame, pd.Series)):
                        json_data = data.to_json(orient='records', indent=2)
                    else:
                        import json
                        json_data = json.dumps(data, indent=2, default=str)
                    
                    st.download_button(
                        label="📥 Download JSON",
                        data=json_data,
                        file_name="exported_data.json",
                        mime="application/json"
                    )
                except Exception as e:
                    st.info("JSON export not available for this data type")

else:
    # Show instructions when no file is uploaded
    st.info("👆 Please upload a pickle file to get started")
    
    # Example section
    with st.expander("ℹ️ About this app"):
        st.markdown("""
        This app helps you explore and analyze pickle files. Supported data types include:
        
        - **Pandas DataFrames/Series** - Full preview with statistics
        - **NumPy arrays** - Shape and data type information
        - **Dictionaries** - Key-value exploration
        - **Lists/Tuples** - Item-by-item inspection
        - **Other Python objects** - Basic information and raw content
        
        ### Features:
        - 📊 Interactive data preview
        - 🔍 Detailed file information
        - 💾 Multiple export formats
        - 🎯 Safe file handling
        """)

# Footer
st.markdown("---")
st.markdown("Built with Streamlit • Upload and explore your pickle files safely")