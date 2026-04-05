from rest_framework import serializers
from .models import User, Record

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        # expose essentials only and keep password write-only
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'role', 'is_active', 'password')
        read_only_fields = ('id',)

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        else:
            # fallback to unusable password for safety
            user.set_unusable_password()
        user.save()
        return user


class RecordSerializer(serializers.ModelSerializer):
    created_by = serializers.PrimaryKeyRelatedField(read_only=True)
    created_by_username = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Record
        fields = ('id', 'amount', 'type', 'category', 'date', 'notes', 'created_by', 'created_by_username')
        read_only_fields = ('id', 'created_by', 'created_by_username')

    def get_created_by_username(self, obj):
        return getattr(obj.created_by, 'username', None)

    def validate_amount(self, value):
        if value < 0:
            raise serializers.ValidationError('Amount must be non-negative.')
        return value

    def validate_type(self, value):
        if value not in ('income', 'expense'):
            raise serializers.ValidationError('Type must be "income" or "expense".')
        return value