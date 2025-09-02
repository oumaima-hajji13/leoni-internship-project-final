document.addEventListener('DOMContentLoaded', () => {
    const letsGoButton = document.getElementById('letsGoButton');

    // Gestionnaire de clic simple pour le bouton
    letsGoButton.addEventListener('click', () => {
        console.log("Bouton Let's Go cliqué !");
        const messageBox = document.createElement('div');
        messageBox.className = 'fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50';
        messageBox.innerHTML = `
            <div class="bg-white p-6 rounded-lg shadow-xl text-center">
                <p class="text-lg font-semibold text-gray-800 mb-4">Navigation vers les offres de stage (simulée).</p>
                <button class="bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-full" onclick="this.parentElement.parentElement.remove()">OK</button>
            </div>
        `;
        document.body.appendChild(messageBox);
    });
});
document.getElementById('letsGoButton').addEventListener('click', function() {
            window.location.href = 'login.html'; // Redirect to login.html
        });
        
