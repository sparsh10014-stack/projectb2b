from flask import Flask, render_template, request

# Import your updated logic function!
from projectMain import run_area_consultation 

app = Flask(__name__)

# This route handles the homepage where the form is located
@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        # 1. Grab what the user typed into your Bootstrap form
        user_budget = request.form.get('budget')
        user_location = request.form.get('location')
        
        # 2. Feed those exact variables into your EZ Connect engine
        # (This runs the pandas analysis and gets the dictionary back)
        recommendation = run_area_consultation(user_location, user_budget)
        
        # 3. Send that dictionary directly to your results page
        return render_template('results.html', rec=recommendation)
    
    # If they just load the website normally (GET request), show the empty form
    return render_template('index.html')

if __name__ == '__main__':
    # debug=True means if we change code, the server restarts automatically
    app.run(debug=True)



#This  is our server    