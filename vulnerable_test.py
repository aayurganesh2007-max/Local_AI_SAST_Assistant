// CLEAN: Uses placeholders (?) and passes data as a separate array
module.exports.userSearch = function (req, res) {
    const query = "SELECT name, id FROM Users WHERE login = ?";
    db.sequelize.query(query, {
        replacements: [req.body.login], // Data is handled safely by the driver
        model: db.User
    }).then(user => {
        // ... logic
    });
}
