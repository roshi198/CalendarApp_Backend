document.getElementById("addCal").onclick  = async function() {

    let resData;
    var node = document.createElement("li");
    var text = document.getElementById("cal_idea").value;
    console.log(text)

    try {
        const response = await fetch("http://0.0.0.0:8000/calendar/calendar_response", {
            method: "POST",
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_prompt: text, 
                get_conversation: "null",
                get_confirm: false
            })
        });

        resData = await response.json();

        if (response.ok) { // Check if the response status is OK (200-299)
            console.log(resData); // Log the response data to the console
        } else {
            console.error(resData); // Log the error response to the console
        }

    } catch (error) { // Catch any errors during the request
        console.error(error); // Log the error to the console
        alert("Error", "Something went wrong."); // Show generic error alert
    }

    let aiResponseText = resData && resData.ai_response ? resData.ai_response : "No response from AI.";

    node.style.whiteSpace = "pre-line";

    var textnode = document.createTextNode("User Prompt: " + text + "\nAI Response: " + aiResponseText);
    node.appendChild(textnode);
    document.getElementById("list_cal").appendChild(node);

    const request = await fetch("http://0.0.0.0:8000/calendar/calendar_request", {
            method: "POST",
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_prompt: text, 
                ai_response: aiResponseText
            })
        });
        reqData = await response.json();
        
        if (response.ok) { // Check if the response status is OK (200-299)
            console.log(reqData); // Log the response data to the console
        } else {
            console.error(reqData); // Log the error response to the console
        }

}


document.getElementById("addEvent").onclick  = async function() {

    let resData;
    var node = document.createElement("li");
    var text = document.getElementById("event_idea").value;
    console.log(text)

    try {
        const response = await fetch("http://0.0.0.0:8000/calendar/event_response", {
            method: "POST",
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_prompt: text, 
                get_conversation: "null",
                get_confirm: false
            })
        });

        resData = await response.json();

        if (response.ok) { // Check if the response status is OK (200-299)
            console.log(resData); // Log the response data to the console
        } else {
            console.error(resData); // Log the error response to the console
        }

    } catch (error) { // Catch any errors during the request
        console.error(error); // Log the error to the console
        alert("Error", "Something went wrong."); // Show generic error alert
    }

    let aiResponseText = resData && resData.ai_response ? resData.ai_response : "No response from AI.";

    node.style.whiteSpace = "pre-line";

    var textnode = document.createTextNode("User Prompt: " + text + "\nAI Response: " + aiResponseText);
    node.appendChild(textnode);

    document.getElementById("list_event").appendChild(node);
        const request = await fetch("http://0.0.0.0:8000/calendar/event_request", {
            method: "POST",
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_prompt: text, 
                ai_response: aiResponseText
            })
        });
        reqData = await response.json();
        
        if (response.ok) { // Check if the response status is OK (200-299)
            console.log(reqData); // Log the response data to the console
        } else {
            console.error(reqData); // Log the error response to the console
        }
}



    
    