const {
    APPROVED_CARD_PREFIX,
    PAYMENT_STATUS,
} = require('../config/settings');
const { hashPassword } = require('../utils/crypto');
const { logger, maskCardNumber } = require('../utils/logger');
const { validateCheckoutPayload } = require('../utils/validators');
const { NotFoundError, ValidationError } = require('../middlewares/errorHandler');

class CheckoutController {
    constructor({
        db,
        courseModel,
        userModel,
        enrollmentModel,
        paymentModel,
        auditLogModel,
    }) {
        this.db = db;
        this.courseModel = courseModel;
        this.userModel = userModel;
        this.enrollmentModel = enrollmentModel;
        this.paymentModel = paymentModel;
        this.auditLogModel = auditLogModel;
    }

    async processCheckout(req, res) {
        const {
            userName,
            email,
            password,
            courseId,
            cardNumber,
        } = validateCheckoutPayload(req.body);

        const course = await this.courseModel.findActiveById(courseId);
        if (!course) {
            throw new NotFoundError('Curso não encontrado');
        }

        logger.info('Processing checkout payment', {
            courseId,
            maskedCard: maskCardNumber(cardNumber),
        });

        const paymentStatus = cardNumber.startsWith(APPROVED_CARD_PREFIX)
            ? PAYMENT_STATUS.PAID
            : PAYMENT_STATUS.DENIED;

        if (paymentStatus === PAYMENT_STATUS.DENIED) {
            throw new ValidationError('Pagamento recusado');
        }

        const enrollmentId = await this.db.transaction(async () => {
            let user = await this.userModel.findByEmail(email);

            if (!user) {
                if (!password) {
                    throw new ValidationError("Campo 'pwd' é obrigatório para novos usuários");
                }

                const passwordHash = hashPassword(password);
                user = await this.userModel.create({
                    name: userName,
                    email,
                    passwordHash,
                });
            }

            const enrollment = await this.enrollmentModel.create({
                userId: user.id,
                courseId,
            });

            await this.paymentModel.create({
                enrollmentId: enrollment.id,
                amount: course.price,
                status: paymentStatus,
            });

            await this.auditLogModel.create(`Checkout curso ${courseId} por ${user.id}`);

            return enrollment.id;
        });

        return res.status(200).json({
            msg: 'Sucesso',
            enrollment_id: enrollmentId,
        });
    }
}

module.exports = CheckoutController;
