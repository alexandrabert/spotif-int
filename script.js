document.addEventListener("DOMContentLoaded", function() {
    
    const mainButtons = document.querySelectorAll(".main-btn");

    mainButtons.forEach(button => {
        button.addEventListener("click", function() {
            const targetId = this.getAttribute("data-target");
            const targetDiv = document.getElementById(targetId);

            if (!targetDiv) return;

            // On ferme toutes les sous-sections
            document.querySelectorAll(".sub-container").forEach(div => {
                div.classList.add("hidden");
            });

            // On ouvre celle qu'on a cliquée
            targetDiv.classList.remove("hidden");
        });
    });

});
