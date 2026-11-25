""" Agent that can be used to interact with the Google GenAI API. Also later used to get info about the sensors and readings. """

from google import genai # This is a module that provides an interface to interact with the Google GenAI API.
from config import get_api_key # This is a function that retrieves the API key from the environment variables. It is used to authenticate the user when interacting with the Google GenAI API.
from google.genai import errors
from google.genai import types # This is a module that provides various types and classes used in the Google GenAI API. It is used to define the structure and behavior of the data exchanged with the API.
from queries import get_latest, get_stats, get_motion_events # These are functions that are defined in the queries.py file. They are used to retrieve sensor readings and statistics from the SQLite database.

MODELS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]


def get_current_value(sensor: str) -> dict:
    """ Get the most recent reading from one home sensor agent
    Args:
        sensor: one of the sensors "living_room_temp", "living_room_humidity", "living_room_motion"
    Returns:
        A dict with a sensor of the dataclass Reading. The dataclass contains these instances
            sensor: str # e.g. living_room_temperature
            value: float # e.g. 22.5
            unit: str # e.g. "°C"
            timestamp: datetime # e.g. "2023-10-01T12:00:00Z"
    """
    print(f"[tool called] get_current_value({sensor}) ") # !r is used to get the string representation of the sensor variable, which is useful for debugging and logging purposes.

    reading = get_latest(sensor) # Calling the query function  from queries.py

    if reading is None:
        return {"error": f"No data for sensor '{sensor}' ."} 
    return {
        "sensor": reading.sensor,
        "value": reading.value,
        "unit": reading.unit,
        "time_utc": reading.timestamp.isoformat(),
    }

def get_sensor_stats(sensor: str, hours: float =1.0) -> dict:
    """
    Get the stats of sensor min, max, avg and count for one sensor over the last N hours.

    Args:
        Sensor: one of the sensors "living_room_temp", "living_room_humidity", "living_room_motion"
        hours: type float, default 1.0, the number of hours to look back for stats

    Returns:
        A dict containing the following. This dict is the exact return type of the function that is being called:
            {"sensor": sensor,
            "hours": hours,
            "min": minimum,
            "max": maximum,
            "avg": round(average, 2),
            "count": count,
            }
    """
    print(f"[tool called] get_sensor_stats({sensor})")
    reading = get_stats(sensor = sensor, hours = hours)

    return reading

def get_sensor_stats(sensor: str, hours: float =1.0) -> dict:
    """
    Get the stats of sensor min, max, avg and count for one sensor over the last N hours.

    Args:
        Sensor: one of the sensors "living_room_temp", "living_room_humidity", "living_room_motion"
        hours: type float, default 1.0, the number of hours to look back for stats

    Returns:
        A dict containing the following. This dict is the exact return type of the function that is being called:
            {"sensor": sensor,
            "hours": hours,
            "min": minimum,
            "max": maximum,
            "avg": round(average, 2),
            "count": count,
            }
    """
    print(f"[tool called] get_sensor_stats({sensor})")
    reading = get_stats(sensor = sensor, hours = hours)

    return reading


def get_motion_history(hours: float = 1.0) -> list[str]:
    """ Return ISO timestamps of all motion detections in the last N hours. """
    print(f"[tool called] get_motion_events({hours})")
    events = get_motion_events(hours = hours)
    return events


def ask(question:str) -> str:
    """ Ask a question to the Google GenAI API and return the response. """
    # genai is a module. Client is a class in the genai module.api_key is a parameter that is passed to the Client class to authenticate the user. 
    # The get_api_key() function retrieves the API key from the environment variables.
    client = genai.Client(api_key=get_api_key()) # client is the instance of the Client class that is used to interact with the Google GenAI API.
    # response is the variable that stores the response from the Google GenAI API
    # client here is the instance of the Client class. models is a property of the Client class that provides access to the models available in the Google GenAI API. 
    # generate_content() is a method of the models property that generates content based on the input provided to it.

    # types is a module that provides various types and classes used in the Google GenAI API. 
    # GenerateContentConfig is a class in the types module that is used to configure the
    # content generation process. tools is a parameter that specifies the tools available for the content generation process.
    # In this case, it includes the get_current_value function, which can be called by the model to retrieve sensor readings. 
    config = types.GenerateContentConfig(tools = [get_current_value, get_sensor_stats, get_motion_history])   
    # since tools = [get_current_value], The docstring of the get_current_value function is used to provide information about the tool to the model

    for model in MODELS:
        try:
            response = client.models.generate_content(
                    model=model, # model string response is the object that stores the response from the Google GenAI API.
                    contents=question,
                    config=config
                )  
            
            return response.text # .text is the property of the response object that contains the text generated by the Google GenAI API.
        except errors.ServerError as e:
            print(f"{model} unavailable ({e.code}), trying next...")
    return "Sorry, all models are busy right now. Please try again later."

if __name__ == "__main__": 
    # Ask a question to the Google GenAI API and print the response
    # print(ask(f"What is the current temperature in the living room?"))
    # print(ask(f"What is the current humidity in the living room?"))
    # print(ask(f"What is the humidity the last 3 hours"))
    # print(ask(f"What is the humidity the last 2 hours and whats the current temperature in the living room?"))

    # print(ask(f"What is the current motion status in the living room?"))
    print(ask(f"What are the motion events in the last 1 hour?"))