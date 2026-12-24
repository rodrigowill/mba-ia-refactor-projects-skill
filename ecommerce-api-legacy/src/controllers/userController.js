const { parsePositiveIntId } = require('../utils/validators');
const { NotFoundError } = require('../middlewares/errorHandler');

class UserController {
    constructor({ userModel }) {
        this.userModel = userModel;
    }

    async deleteUser(req, res) {
        const userId = parsePositiveIntId(req.params.id, 'id');
        const deletedCount = await this.userModel.deleteById(userId);

        if (deletedCount === 0) {
            throw new NotFoundError('Usuário não encontrado');
        }

        return res.status(200).json({
            msg: 'Usuário e registros relacionados deletados com sucesso',
            deleted_user_id: userId,
        });
    }
}

module.exports = UserController;
