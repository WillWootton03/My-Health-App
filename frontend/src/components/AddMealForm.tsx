import React, {useState} from "react";

const AddMealForm = ({addMeal}) => {
    const [mealName, setMealName] = useState('')

    const handleSubmit = (event) => {
        event.preventDefault();
        if (mealName) {
            addMeal(mealName);
            setMealName('');
        }
    };

    return (
        <form onSubmit={handleSubmit}>
            <input 
                type="text"
                value={mealName}
                onChange={(e) => setMealName(e.target.value)}
                placeholder="Enter Meal Name"
            />
            <button type="submit">Add Meal</button>
        </form>
    );
}
