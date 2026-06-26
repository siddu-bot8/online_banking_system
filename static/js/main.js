document.addEventListener("DOMContentLoaded", function() {
  console.log("Banking system frontend loaded!");

  // Simple form validation
  const transferForm = document.querySelector("form[action='/transfer']");
  if (transferForm) {
    transferForm.addEventListener("submit", function(e) {
      const amount = parseFloat(transferForm.amount.value);
      if (amount <= 0) {
        e.preventDefault();
        alert("Amount must be greater than zero!");
      }
    });
  }
});
